import streamlit as st
import pandas as pd
import plotly.express as px
import requests

st.set_page_config(page_title="EcoViz Agro Dashboard", layout="wide")
st.title("🌾 EcoViz Agro Dashboard")
st.subheader("Climate-Resilient Farming Decision Support for Northern Nigeria")

# ====================== LOAD DATA ======================
@st.cache_data
def load_data():
    return pd.read_csv("sample_northern_nigeria_data.csv")

df = load_data()

# Sidebar Filters
st.sidebar.header("Filters")
selected_state = st.sidebar.multiselect("Select State(s)", options=df['State'].unique(), default=df['State'].unique())
selected_crop = st.sidebar.multiselect("Select Crop(s)", options=df['Crop'].unique(), default=df['Crop'].unique())

filtered_df = df[(df['State'].isin(selected_state)) & (df['Crop'].isin(selected_crop))]

# Tabs
tab1, tab2, tab3 = st.tabs(["📊 Data Explorer", "🌧️ Climate Insights", "🔮 Yield Prediction & Recommendations"])

# ====================== TAB 1: DATA EXPLORER ======================
with tab1:
    st.header("Data Explorer")
    st.dataframe(filtered_df.head(15))
    st.subheader("Summary Statistics")
    st.write(filtered_df.describe())

# ====================== TAB 2: CLIMATE INSIGHTS ======================
with tab2:
    st.header("Climate Insights")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Rainfall vs Yield")
        fig1 = px.scatter(filtered_df, x="Rainfall_mm", y="Yield_ton_ha", 
                          color="Crop", size="Soil_Moisture_%", hover_data=["State"])
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        st.subheader("Correlation Heatmap")
        numeric_df = filtered_df.select_dtypes(include='number')
        fig2 = px.imshow(numeric_df.corr(), text_auto=True, aspect="auto")
        st.plotly_chart(fig2, use_container_width=True)

# ====================== TAB 3: YIELD PREDICTION + RECOMMENDATIONS ======================
with tab3:
    st.header("Yield Prediction & Recommendations")

    # --- NASA POWER Section ---
    st.subheader("🌍 Fetch Weather Data from NASA POWER")
    col_lat, col_lon = st.columns(2)
    
    with col_lat:
        latitude = st.number_input("Latitude", value=11.5, step=0.1)
    with col_lon:
        longitude = st.number_input("Longitude", value=8.5, step=0.1)

    if st.button("Fetch NASA Weather Data"):
        try:
            url = f"https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M,PRECTOTCORR&community=AG&longitude={longitude}&latitude={latitude}&start=20240101&end=20241231&format=JSON"
            response = requests.get(url).json()
            
            temp_values = list(response['properties']['parameter']['T2M'].values())
            rain_values = list(response['properties']['parameter']['PRECTOTCORR'].values())
            
            avg_temp = round(sum(temp_values) / len(temp_values), 1)
            total_rain = round(sum(rain_values), 1)
            
            st.success("Weather data fetched successfully!")
            st.write(f"**Average Temperature:** {avg_temp}°C")
            st.write(f"**Total Rainfall:** {total_rain} mm")
            
            st.session_state.nasa_temp = float(avg_temp)
            st.session_state.nasa_rain = float(total_rain)
            
        except Exception as e:
            st.error("Failed to fetch data. Please check the coordinates.")

    st.markdown("---")

    # Input Form
    with st.form("prediction_form"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            rainfall = st.number_input(
                "Rainfall (mm)", 
                min_value=0.0, 
                value=float(st.session_state.get("nasa_rain", 450.0)),
                step=1.0
            )
            temperature = st.number_input(
                "Temperature (°C)", 
                min_value=15.0, 
                max_value=45.0, 
                value=float(st.session_state.get("nasa_temp", 32.0)),
                step=0.1
            )
            soil_moisture = st.number_input(
                "Soil Moisture (%)", 
                min_value=0.0, 
                max_value=100.0, 
                value=55.0,
                step=1.0
            )
        
        with col2:
            ph = st.number_input("Soil pH", min_value=3.0, max_value=9.0, value=6.0, step=0.1)
            nitrogen = st.number_input("Nitrogen (mg/kg)", min_value=0.0, value=0.15, step=0.01)
            phosphorus = st.number_input("Phosphorus (mg/kg)", min_value=0.0, value=15.0, step=0.1)
        
        with col3:
            potassium = st.number_input("Potassium (mg/kg)", min_value=0.0, value=0.25, step=0.01)
            organic_matter = st.number_input("Organic Matter (%)", min_value=0.0, value=2.0, step=0.1)
            zinc = st.number_input("Zinc (mg/kg)", min_value=0.0, value=0.8, step=0.1)
        
        crop_type = st.selectbox("Select Crop", ["Maize", "Sorghum", "Millet", "Rice", "Cowpea"])
        
        submitted = st.form_submit_button("Get Prediction & Recommendations")

    if submitted:
        # Yield Prediction
        current_yield = round(
            0.008 * rainfall + 
            0.05 * soil_moisture - 
            0.03 * (temperature - 30) + 
            3.5 * nitrogen + 
            1.8 * (phosphorus / 10) + 
            1.5 * organic_matter + 1.2, 2
        )

        # Improved Yield
        improvement = 0.22 if organic_matter < 2.0 else 0.12
        improved_yield = round(current_yield * (1 + improvement), 2)

        # Display Results
        st.subheader("📈 Yield Prediction Results")
        col_y1, col_y2, col_y3 = st.columns(3)
        
        with col_y1:
            st.metric("Current Predicted Yield", f"{current_yield} tons/ha")
        with col_y2:
            st.metric("Potential Yield (if followed)", f"{improved_yield} tons/ha", 
                      delta=f"+{round(improved_yield - current_yield, 2)}")
        with col_y3:
            st.metric("Improvement", f"+{round(improvement * 100, 1)}%")

        # ====================== RECOMMENDATIONS ======================
        st.subheader("📋 Recommendations")

        def show_card(title, content):
            with st.container(border=True):
                st.markdown(f"**{title}**")
                st.markdown(content)

        if ph < 5.5:
            show_card("🧪 pH Correction", 
                "Apply **Agricultural Lime** at **1.5 – 2.0 tons/ha** (2–3 weeks before planting).")

        if organic_matter < 1.5:
            show_card("🌱 Soil Health Improvement", 
                "Apply during land preparation:<br>"
                "• **Cow Dung**: 5 tons/ha<br>"
                "• **Compost**: 4 tons/ha<br>"
                "• **Richyiel Organic Fertilizer**: 4 tons/ha")
        elif organic_matter < 2.5:
            show_card("🌱 Soil Health Improvement", 
                "Apply **Richyiel Organic Fertilizer** (3 tons/ha) + **Cow Dung** (4 tons/ha).")

        if crop_type == "Maize":
            show_card("🌾 Fertilizer Recommendation", 
                "Apply **4 bags of NPK 15-15-15** at planting + **2.5 bags of Urea** at 4–6 weeks.")
        elif crop_type in ["Sorghum", "Millet"]:
            show_card(f"🌾 Fertilizer Recommendation ({crop_type})", 
                "Apply **3 bags of NPK 15-15-15** at planting.")

        if zinc < 0.6:
            show_card("🔬 Micronutrient", 
                "Apply **Zinc Sulphate** (10–15 kg/ha or foliar spray at 3 weeks).")

        st.caption("Recommendations are based on your inputs and general guidelines for Northern Nigeria.")