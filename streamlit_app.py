# Import Python packages
import streamlit as st
import requests
from snowflake.snowpark.functions import col

# Write directly to the app
st.title("Customize Your Smoothie :cup_with_straw:")
st.write(
    """
    Choose the fruits you want in your custom Smoothie!
    """
)
try:
    cnx = st.connection("Snowflake")
    session = cnx.session()
    
    my_dataframe = session.table("smoothies.public.orders") \
        .filter(col("ORDER_FILLED") == 0) \
        .collect()
    if my_dataframe:
        editable_df = st.data_editor(my_dataframe)
        submitted = st.button('Submit')
        if submitted:    
            og_dataset = session.table("smoothies.public.orders")
            edited_dataset = session.create_dataframe(editable_df)
    
            try:
                og_dataset.merge(
                    edited_dataset, 
                    (og_dataset['ORDER_UID'] == edited_dataset['ORDER_UID']),
                    [when_matched().update({'ORDER_FILLED': edited_dataset['ORDER_FILLED']})]
                )
                st.write('Order(s) updated!')
            except:
                st.write('something went wrong!')
    else:
        st.success('No pending orders')
except(e):
    st.write('error')
    st.write(e)
