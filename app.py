import streamlit as st
import pandas as pd
import plotly.express as px
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score

st.set_page_config(page_title="EcoViz Agro Dashboard", layout="wide")

st.title("🌾 EcoViz Agro Dashboard")
st.subheader("Low-Cost Data Analytics & Visualization for Climate-Resilient Farming in Northern Nigeria")

# Load data
@st.cache_data
def load_data():
    return pd.read_csv("sample_northern_nigeria_data.csv")

df = load_data()

# Sidebar
st.sidebar.header("Filters")
selected_state = st.sidebar.multiselect("Select State(s)", options=df['State'].unique(), default=df['State'].unique())
selected_crop = st.sidebar.multiselect("Select Crop(s)", options=df['Crop'].unique(), default=df['Crop'].unique())

filtered_df = df[(df['State'].isin(selected_state)) & (df['Crop'].isin(selected_crop))]

# Tabs
tab1, tab2, tab3 = st.tabs(["📊 Data Explorer", "🌧️ Climate Insights", "🔮 Yield Prediction"])

with tab1:
    st.write("### Data Preview")
    st.dataframe(filtered_df.head(10))

with tab2:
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

with tab3:
    st.write("### 🔮 Yield Prediction Model")
    st.info("Simple Linear Regression model trained on sample Northern Nigeria data.")

    # Prepare data for model
    X = df[['Rainfall_mm', 'Soil_Moisture_%']]
    y = df['Yield_ton_ha']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
    model = LinearRegression()
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    r2 = r2_score(y_test, y_pred)

    st.write(f"**Model Performance (R² score):** {r2:.3f}")

    # User input for prediction
    st.write("#### Predict Yield for New Conditions")
    col_a, col_b = st.columns(2)
    with col_a:
        rainfall = st.number_input("Rainfall (mm)", min_value=0, value=450)
    with col_b:
        soil_moisture = st.number_input("Soil Moisture (%)", min_value=0, max_value=100, value=65)

    if st.button("Predict Yield"):
        prediction = model.predict([[rainfall, soil_moisture]])[0]
        st.success(f"**Predicted Yield: {prediction:.2f} ton/ha**")

st.success("✅ Dashboard is running successfully!")
st.info("Next step: We can add smarter recommendations or PDF export.")

# Footer
st.caption("EcoViz Agro Dashboard | Thesis Project - Northern Nigeria")