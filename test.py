import streamlit as st 
import pandas as pd
import numpy as np 
from datetime import date , time , datetime

## Setting the page configurations

st.set_page_config(
    page_title="Streamlit UI Showcase",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

## Title and desciption
st.title("😍 Welcome to the Dashboard")
st.markdown("""
This app demonstrates all the major UI components available in Streamlit.
Use this as a visual reference while learning Streamlit.
            """)

### Creating tabs for the better organising

tab1 , tab2 , tab3 , tab4 , tab5 , tab6 = st.tabs([
    "Text and Data",
    "Input Widgets",
    "Media and LAyouts",
    "Status and Progress",
    "Sidebar Demo",
    "All components"
])

with tab1:
    st.header("Text Elements")
    st.write("`st.write()`: The most versatile command - can display almost anything!")
    st.text("st.text(): Fixed width and monospace text")
    st.markdown("**st.markdown()**: Supports _Markdown_ formatting")
    st.latex(r"st.latex(): LaTeX\ E = mc^2")
    st.header("Data Display")

    ## Sample dataframe
    df = pd.DataFrame({
        'name' : ['Anshu','Priyanshu','Ram','John'],
        'Age' : [25,30,35,40] ,
        'Score' : [90 , 80 , 95 , 100] 
    })
    st.dataframe(df)
    st.table(df.head(2))
    st.json({"name": "John", "age": 30, "city": "New York"})  # JSON display
    st.metric("Temperature", "70 °F", "1.2 °F")  # Metric display

with tab2:
    st.header("Input Widgets")
    col1 , col2 = st.columns(2)

    with col1:
        st.subheader("Basic Inputs")
        st.button("Button")
        st.checkbox("Checkbox")
        st.radio("Radio Buttions" , options= ["Option A", "Option B", "Option C"])
        st.selectbox("SelectBox" , options= ["Choice1" , "Choice2" , "Choice3"])
        st.multiselect("Multiselect (st.multiselect)", options=["Apple", "Banana", "Orange", "Mango"])

    with col2:
        st.subheader("Advanced Inputs")
        st.slider("Slider", 0, 100, 50)
        st.select_slider("Select Slider", options=["Poor", "Fair", "Good", "Excellent"])
        st.text_input("Text Input", placeholder="Enter text here")
        st.number_input("Number Input", min_value=0, max_value=100, value=50)
        st.text_area("Text Area", placeholder="Enter longer text here")

    st.subheader("Other Inputs")
    col3, col4, col5 = st.columns(3)

    with col3:
        st.date_input("Date_Input" , value = date.today())

    with col4:
        st.time_input("Time Input", value=time(12, 0))

    with col5:
        st.file_uploader("File Uploader")
        st.color_picker("Color Picker", "#00f900")
        st.camera_input("Camera Input")


### Media and Layouts
with tab3:
    st.header("Media Elements")
    col1 , col2 , col3 = st.columns(3)
    
    with col1:
        st.image("https://static.streamlit.io/examples/cat.jpg", caption="Image")
    with col2:
        st.audio("https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3", format="audio/mp3")
        st.write("Audio")
    with col3:
        st.video("https://www.youtube.com/watch?v=aqz-KE-bpKQ")
        st.write("Video")

    st.header("Layouts")
    st.subheader("Columns")

    col1,col2,col3 = st.columns([1,2,1])
    with col1:
        st.write("Column 1")
        st.button("Button 1")
    with col2:
        st.write("Column 2 (wider)")
        st.button("Button 2")
    with col3:
        st.write("Column 3")
        st.button("Button 3")
    

    st.subheader("Expander")

    with st.expander("Click to expand"):
        st.write("This content was hidden but now is visible!")
        st.image("https://static.streamlit.io/examples/dice.jpg")

    st.subheader("Container (st.container)")
    container = st.container()
    container.write("This is inside a container")
    st.write("This is outside the container")
    container.button("Button in container")
        
### Tab4 Status and Progress

with tab4:
    st.header("Status Elements")
    st.success("Success Message")
    st.info("INfo Message")
    st.warning("This is warning message")
    st.error("This is error message")

    st.header("Progress Elements")

    progress_bar = st.progress(30)
    progress_value = 70  # Example value
    progress_bar.progress(progress_value)
    st.write(f"Progress Bar - {progress_value}%")

    with st.spinner("Waiting..."):
        st.write("Spinner shows the loading content")

    if st.button("Show balloons"):
        st.balloons()
        st.write("Balloons")
    
    if st.button("Show snow"):
        st.snow()
        st.write("Snow")

### SideBar Demo
with tab5:

    st.header("Sidebar Components")
    st.write("All components can also be placed in the sidebar using `st.sidebar.[component]`")
    st.image("https://i.imgur.com/7Uq3t86.png", caption="Example of sidebar layout")
    st.info("Check out the actual sidebar on the left to see these components in action!")

    # Add widgets to sidebar
    st.sidebar.title('Navigation')
    selected_page = st.sidebar.radio(
    'Go to',
    ['Home', 'Data Analysis', 'About']
    )
    # Add filters to sidebar
    st.sidebar.header('Filters')
    department = st.sidebar.selectbox(
    'Select Department',
    ['Sales', 'Marketing', 'Engineering']
    )
    date_range = st.sidebar.date_input('Select Date Range')

    # Main content area
    st.write(f'Page: {selected_page}')
    st.write(f'Department: {department}')

### Tab 6 now (All collection)
with tab6:
    st.header("All components in one view")
    st.write("This tab shows most Streamlit components together for quick reference")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Text Elements**")
        st.write("Regular text")
        st.text("Fixed width text")
        st.markdown("**Markdown** support")
        st.latex(r"E = mc^2")
        
        st.write("**Inputs**")
        st.button("Button New")
        st.checkbox("Checkbox New")
        st.radio("Options", ["A", "B", "C"])
        st.selectbox("Choose", ["X", "Y", "Z"])
        st.slider("Value", 0, 100, 50)
        
    with col2:
        st.write("**Data Display**")
        sample_df = pd.DataFrame({"A": [1, 2, 3], "B": [4, 5, 6]})
        st.dataframe(sample_df)
        st.metric("Score", "85", "5")
        
        st.write("**Status**")
        st.success("Success!")
        st.warning("Warning!")
        st.info("Information")
        st.error("Error occurred")
        
        st.progress(75)


### Footer

st.sidebar.markdown("---")
st.sidebar.info("This app demonstrates the UI components available in Streamlit. "
               "Use it as a reference while learning!")