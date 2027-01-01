from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from src.exception import CustomException
from bs4 import BeautifulSoup as bs
from urllib.parse import quote
import pandas as pd
import shutil
import sys
import time


class ScrapeReviews:
    def __init__(self,
                 product_name: str,
                 no_of_products: int):
        options = Options()
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")
        options.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )

        # On a Linux server, use the installed Chromium
        chromium = shutil.which("chromium")
        chromedriver = shutil.which("chromedriver")

        if chromium and chromedriver:
            options.binary_location = chromium
            self.driver = webdriver.Chrome(
                service=Service(chromedriver), options=options
            )
        else:
            self.driver = webdriver.Chrome(options=options)

        self.product_name = product_name
        self.no_of_products = no_of_products

    def scrape_product_urls(self, product_name):
        try:
            search_string = product_name.replace(" ", "-")
            encoded_query = quote(search_string)

            self.driver.get(
                f"https://www.myntra.com/{search_string}?rawQuery={encoded_query}"
            )
            time.sleep(3)
            myntra_html = bs(self.driver.page_source, "html.parser")

            product_urls = []
            for result in myntra_html.find_all("ul", {"class": "results-base"}):
                for link in result.find_all("a", href=True):
                    product_urls.append(link["href"])

            return product_urls

        except Exception as e:
            raise CustomException(e, sys)

    def extract_reviews(self, product_link):
        try:
            self.driver.get("https://www.myntra.com/" + product_link)
            time.sleep(3)
            page = bs(self.driver.page_source, "html.parser")

            # Default values, used if something is missing on the page
            self.product_title = page.title.text if page.title else "No title"
            self.product_rating_value = "No rating"
            self.product_price = "No price"

            for item in page.find_all("div", {"class": "index-overallRating"}):
                self.product_rating_value = item.find("div").text

            for item in page.find_all("span", {"class": "pdp-price"}):
                self.product_price = item.text

            return page.find("a", {"class": "detailed-reviews-allReviews"})

        except Exception as e:
            raise CustomException(e, sys)

    def scroll_to_load_reviews(self):
        last_height = self.driver.execute_script(
            "return document.body.scrollHeight"
        )

        while True:
            self.driver.execute_script("window.scrollBy(0, 1000);")
            time.sleep(3)

            new_height = self.driver.execute_script(
                "return document.body.scrollHeight"
            )
            if new_height == last_height:
                break
            last_height = new_height

    def extract_products(self, product_reviews):
        try:
            review_link = "https://www.myntra.com" + product_reviews["href"]
            self.driver.get(review_link)
            time.sleep(3)
            self.scroll_to_load_reviews()

            review_html = bs(self.driver.page_source, "html.parser")

            user_rating, user_comment, user_name = [], [], []
            for box in review_html.find_all(
                "div", {"class": "detailed-reviews-userReviewsContainer"}
            ):
                user_rating = box.find_all(
                    "div", {"class": "user-review-main user-review-showRating"}
                )
                user_comment = box.find_all(
                    "div", {"class": "user-review-reviewTextWrapper"}
                )
                user_name = box.find_all("div", {"class": "user-review-left"})

            reviews = []
            for i in range(len(user_rating)):
                try:
                    rating = (
                        user_rating[i]
                        .find("span", class_="user-review-starRating")
                        .get_text()
                        .strip()
                    )
                except Exception:
                    rating = "No rating Given"
                try:
                    comment = user_comment[i].text
                except Exception:
                    comment = "No comment Given"
                try:
                    name = user_name[i].find("span").text
                except Exception:
                    name = "No Name given"
                try:
                    date = user_name[i].find_all("span")[1].text
                except Exception:
                    date = "No Date given"

                reviews.append({
                    "Product Name": self.product_title,
                    "Over_All_Rating": self.product_rating_value,
                    "Price": self.product_price,
                    "Date": date,
                    "Rating": rating,
                    "Name": name,
                    "Comment": comment,
                })

            return pd.DataFrame(
                reviews,
                columns=[
                    "Product Name",
                    "Over_All_Rating",
                    "Price",
                    "Date",
                    "Rating",
                    "Name",
                    "Comment",
                ],
            )

        except Exception as e:
            raise CustomException(e, sys)

    def get_review_data(self) -> pd.DataFrame:
        try:
            product_urls = self.scrape_product_urls(self.product_name)
            product_details = []

            for product_url in product_urls:
                if len(product_details) >= self.no_of_products:
                    break

                review = self.extract_reviews(product_url)
                if review:
                    product_details.append(self.extract_products(review))

            if not product_details:
                raise Exception(
                    "No reviews found. Myntra may have blocked the browser "
                    "or changed its page."
                )

            data = pd.concat(product_details, axis=0)
            data.to_csv("data.csv", index=False)
            return data

        except Exception as e:
            raise CustomException(e, sys)

        finally:
            self.driver.quit()