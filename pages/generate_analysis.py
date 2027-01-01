import streamlit as st
from src.cloud_io import MongoIO
from src.utils import fetch_product_names_from_cloud
from src.data_report.generate_data_report import DashboardGenerator

st.title("Saved Review Analysis")

try:
    mongo_con = MongoIO()
    products = fetch_product_names_from_cloud()

    if not products:
        st.info("No saved reviews yet.")
    else:
        product = st.selectbox("Choose a saved product", sorted(products))
        data = mongo_con.get_reviews(product_name=product)
        data = data.drop(columns=["_id"], errors="ignore")
        st.dataframe(data)

        if st.button("Generate Analysis"):
            dashboard = DashboardGenerator(data)
            dashboard.display_general_info()
            dashboard.display_product_sections()

except Exception as e:
    print(e)
    st.error("Could not load the saved reviews. Please try again later.")