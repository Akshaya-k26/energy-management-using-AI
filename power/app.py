import streamlit as st
from main import PowerManagementSystem
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="Energy Management AI",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #667eea;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize system
@st.cache_resource
def init_system():
    return PowerManagementSystem()

# Main app
def main():
    st.markdown('<h1 class="main-header"> Energy Management AI Assistant</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Powered by Multi-Agent AI System</p>', unsafe_allow_html=True)
    
    try:
        system = init_system()
    except Exception as e:
        st.error(f" Error initializing system: {e}")
        st.stop()
    
    # Sidebar
    with st.sidebar:
        st.header(" Quick Stats")
        
        # Get data summary
        date_range = system.data_agent.get_date_range()
        regions = system.data_agent.get_all_regions()
        
        st.metric("Total Records", len(system.data_agent.df))
        st.metric("Regions", len(regions))
        st.metric("Date Range", f"{date_range['total_days']} days")
        
        st.divider()
        
        st.header(" Sample Queries")
        sample_queries = [
            "What was peak demand?",
            "Were there any supply deficits?",
            "Summarize outages",
            "Show regional analysis",
            "Give me key insights"
        ]
        
        for q in sample_queries:
            if st.button(q, use_container_width=True):
                st.session_state.query = q
    
    # Main content area
    tab1, tab2, tab3 = st.tabs([" AI Assistant", " Analytics", " Data View"])
    
    # Tab 1: AI Assistant
    with tab1:
        st.subheader("Ask the AI Assistant")
        
        # Query input
        query = st.text_input(
            "Your Question:",
            value=st.session_state.get('query', ''),
            placeholder="e.g., What was peak demand?",
            key="query_input"
        )
        
        col1, col2 = st.columns([1, 5])
        with col1:
            ask_button = st.button(" Ask", type="primary", use_container_width=True)
        
        if ask_button and query:
            with st.spinner(" Analyzing..."):
                response = system.process_query(query)
                st.success(" Analysis Complete!")
                st.markdown("###  Response:")
                st.write(response)
    
    # Tab 2: Analytics
    with tab2:
        st.subheader(" Data Analytics Dashboard")
        
        df = system.data_agent.df
    
        # Regional demand chart
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Demand by Region")
            regional_avg = df.groupby('region')['demand_mw'].mean().reset_index()
            fig = px.bar(
                regional_avg,
                x='region',
                y='demand_mw',
                color='region',
                title='Average Demand by Region'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### Supply vs Demand")
            comparison = df.groupby('region')[['demand_mw', 'supply_mw']].mean().reset_index()
            fig = go.Figure()
            fig.add_trace(go.Bar(name='Demand', x=comparison['region'], y=comparison['demand_mw']))
            fig.add_trace(go.Bar(name='Supply', x=comparison['region'], y=comparison['supply_mw']))
            fig.update_layout(barmode='group', title='Supply vs Demand Comparison')
            st.plotly_chart(fig, use_container_width=True)
        
        # Deficit analysis
        st.markdown("####  Supply Deficit Analysis")
        deficits = system.analysis_agent.analyze_supply_deficit(df)
        
        if deficits:
            deficit_df = pd.DataFrame(deficits)
            st.dataframe(deficit_df, use_container_width=True)
            st.warning(f"Found {len(deficits)} instances of supply deficits")
        else:
            st.success(" No supply deficits detected!")
    
    # Tab 3: Data View
    with tab3:
        st.subheader(" Raw Data View")
        
        # Filters
        col1, col2 = st.columns(2)
        with col1:
            selected_region = st.selectbox("Filter by Region", ["All"] + system.data_agent.get_all_regions())
        
        # Display data
        if selected_region == "All":
            display_df = df
        else:
            display_df = system.data_agent.filter_by_region(selected_region)
        
        st.dataframe(display_df, use_container_width=True)
        st.info(f"Showing {len(display_df)} records")

if __name__ == "__main__":
    main()