import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import io
import warnings
warnings.filterwarnings('ignore')

st.set_page_config(page_title='Analyze Your Data', page_icon= '📈', layout='wide')

st.title('📊 Dynamic EDA App')
st.write('Upload A **CSV** or An **Excel** File To Explore Your Data Interactively!')

# for uploading file
uploaded_file = st.file_uploader('📁 Upload A .CSV or .XLSX File. XLS files are not supported.', type=['csv','xlsx'])

if uploaded_file is not None:
    try:
        
        # Get file extension
        file_name = uploaded_file.name
        st.write(uploaded_file.name)

        if file_name.endswith(".csv"):
            data = pd.read_csv(uploaded_file)

        elif file_name.endswith(".xlsx"):
            data = pd.read_excel(uploaded_file)

        # streamlit read boolean as checkboxes
        # converting boolean values to str 
        bool_cols = data.select_dtypes(include=['bool']).columns
        data[bool_cols] = data[bool_cols].astype('str')
    except Exception as e:
        st.error('Could Not Read Your File. Please Check The File Format.')
        st.exception(e)
        st.stop

    st.success('✅ File Uploaded Successfully!')

    # explicitly convert date-like columns (if any) to datetime before calling st.dataframe()
    for col in data.columns:
        if data[col].dtype == "object":
            try:
                data[col] = pd.to_datetime(data[col], errors="raise")
            except Exception:
                pass  # keep as string if not a date

    # Preview of Data
    st.write('### Preview Of Data')
    st.dataframe(data.head()) # display table

    # Data Overview
    st.write('### Data Overview')
    # how many rows
    st.write('No of Rows', data.shape[0])
    # how many columns
    st.write('No of Columns', data.shape[1])
    st.write('No of Missing Values', data.isnull().sum().sum())
    st.write('No of Duplicated Values', data.duplicated().sum())

    st.write('### Complete Summary of Dataset')
    # This creates a text container in memory
    buffer = io.StringIO()
    # prints into the buffer instead of the screen
    data.info(buf= buffer)
    i = buffer.getvalue()
    st.text(i)

    st.write('🔢 Statistical Summary (Numeric Features)')
    numeric_cols = data.select_dtypes(include='number') # 'number' is a shortcut that includes all numeric dtypes
    if not numeric_cols.empty:
        st.dataframe(numeric_cols.describe())
    else:
        st.info("No numeric columns found in this dataset.")

    st.write('📄 Statistical Summary For Non-Numerical Features')
    non_numeric_cols = data.select_dtypes(include=['object', 'bool'])
    if not non_numeric_cols.empty:
        st.dataframe(non_numeric_cols.describe())
    else:
        st.info("No non-numerical columns found.")

    st.write('✂️ Select The Desired Column For Analysis')
    # multiselect needs a list
    selected_columns = st.multiselect('Choose Columns', data.columns.tolist())

    if selected_columns:
        st.dataframe(data[selected_columns].head())
    else:
        st.info('No Columns Selected. Showing Full Dataset')
        st.dataframe(data.head())

    st.write('📊 Data Visualization')
    st.write('### Select Columns for Data Visualization')
    columns = data.columns.tolist()
    # Example: user selects chart type
    chart_type = st.selectbox("Choose Chart Type", ["Line", "Scatter", "Bar", "Boxplot"])
    x_axis = st.selectbox('Select Columns For X-Axis', options = columns)
    y_axis = st.selectbox('Select Columns For Y-Axis', options = columns)

    # Create three columns: left, center, right
    col1, col2, col3 = st.columns([1, 3, 1]) # [3, 3, 3] → relative widths of the columns

    with col2:  # place button in the center column
        # Generate chart only when button is pressed
        if st.button("Generate Chart"):
            fig, ax = plt.subplots()

            if chart_type == "Line":
                ax.plot(data[x_axis], data[y_axis])
            elif chart_type == "Scatter":
                ax.scatter(data[x_axis], data[y_axis])
            elif chart_type == "Bar":
                ax.bar(data[x_axis], data[y_axis])
            elif chart_type == "Boxplot":
                ax.boxplot(data[y_axis])  # usually only y for boxplot

            ax.set_xlabel(x_axis)
            ax.set_ylabel(y_axis)
            ax.set_title(f"{chart_type} Chart: {x_axis} vs {y_axis}")
            plt.xticks(rotation=45, ha='right')
            st.pyplot(fig)

else:
    st.info('Please Upload A CSV Or An Excel File To Get Started')