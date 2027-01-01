import streamlit as st
from src.cloud_io import MongoIO
from src.constants import SESSION_PRODUCT_KEY
from src.scrapper.scrape import ScrapeReviews

st.set_page_config("myntra-review-scrapper")

st.title("Myntra Review Scrapper")
st.info(
    "Live scraping works when run locally. On this online demo, Myntra may "
    "block it, so open 'generate analysis' in the sidebar to see saved reviews."
)
st.session_state["data"] = False


def form_input():
    product = st.text_input("Search Products")
    st.session_state[SESSION_PRODUCT_KEY] = product
    no_of_products = st.number_input("No of products to search",
                                     step=1,
                                     min_value=1)

    if st.button("Scrape Reviews"):
        if not product.strip():
            st.warning("Please enter a product name.")
            return

        try:
            scrapper = ScrapeReviews(
                product_name=product,
                no_of_products=int(no_of_products)
            )
            scrapped_data = scrapper.get_review_data()
        except Exception as e:
            print(e)
            st.warning(
                "Could not scrape reviews. Please see the saved reviews on "
                "the 'generate analysis' page."
            )
            return

        st.session_state["data"] = True
        st.dataframe(scrapped_data)

        mongoio = MongoIO()
        mongoio.store_reviews(product_name=product, reviews=scrapped_data)
        print("Stored Data into mongodb")


if __name__ == "__main__":
    form_input()