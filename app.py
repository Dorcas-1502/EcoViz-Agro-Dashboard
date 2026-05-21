import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="EcoViz Agro Dashboard", layout="wide")

st.title("🌾 EcoViz Agro Dashboard")
st.subheader("Low-Cost Data Analytics & Visualization for Climate-Resilient Farming in Northern Nigeria")

# Sidebar filters
st.sidebar.header("Filters")

# Load sample data
@st.cache_data
def load_data():
    return pd.read_csv("sample_northern_nigeria_data.csv")

df = load_data()

# Filters
selected_state = st.sidebar.multiselect("Select State(s)", options=df['State'].unique(), default=df['State'].unique())
selected_crop = st.sidebar.multiselect("Select Crop(s)", options=df['Crop'].unique(), default=df['Crop'].unique())

# Filter the data
filtered_df = df[(df['State'].isin(selected_state)) & (df['Crop'].isin(selected_crop))]

st.write("### 📊 Data Preview")
st.dataframe(filtered_df.head(10))

# Visualizations
col1, col2 = st.columns(2)

with col1:
    st.write("### Rainfall vs Yield")
    fig1 = px.scatter(filtered_df, x="Rainfall_mm", y="Yield_ton_ha", 
                      color="Crop", size="Soil_Moisture_%", 
                      hover_data=["State"], title="Impact of Rainfall on Crop Yield")
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.write("### Correlation Heatmap")
    corr = filtered_df.select_dtypes(include='number').corr()
    fig2 = px.imshow(corr, text_auto=True, aspect="auto", title="Correlation Matrix")
    st.plotly_chart(fig2, use_container_width=True)

st.success("✅ Dashboard is running successfully!")
st.info("Next step: We will add yield prediction and better recommendations.")

# Run this in terminal: streamlit run app.py