"""
Streamlit App for Multi-Agent Wealth Management System
Provides real-time streaming of analysis results using Agent1_fixed (1).csv
"""

import streamlit as st
import pandas as pd
import json
import time
import os
import sys
from datetime import datetime
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go

# Add the current directory to Python path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from autogen_agents.orchestration_agent import OrchestrationAgent
from gemini_client import GeminiClient
import config

# Page configuration
st.set_page_config(
    page_title="Multi-Agent Wealth Management",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .agent-status {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .status-success { background-color: #d4edda; border: 1px solid #c3e6cb; }
    .status-running { background-color: #fff3cd; border: 1px solid #ffeaa7; }
    .status-error { background-color: #f8d7da; border: 1px solid #f5c6cb; }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    .progress-container {
        background-color: #e9ecef;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def load_client_data():
    """Load the client data from CSV"""
    try:
        csv_file = config.DATA_FILE
        if not os.path.exists(csv_file):
            st.error(f"CSV file not found: {csv_file}")
            return None
        
        # Load CSV data
        df = pd.read_csv(csv_file)
        
        # Extract client profile information
        client_profile = {
            "name": df.iloc[0].get("profile__name", "Unknown"),
            "age": df.iloc[0].get("profile__age", "Unknown"),
            "marital_status": df.iloc[0].get("profile__marital_status", "Unknown"),
            "income": df.iloc[0].get("employment__salary_gross_annual", 0),
            "location": f"{df.iloc[0].get('profile__residency__city', 'Unknown')}, {df.iloc[0].get('profile__residency__state', 'Unknown')}"
        }
        
        return df, client_profile
    except Exception as e:
        st.error(f"Error loading CSV data: {str(e)}")
        return None

def display_client_profile(client_profile):
    """Display client profile information"""
    st.markdown("### 👤 Client Profile")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Name", client_profile["name"])
    with col2:
        st.metric("Age", client_profile["age"])
    with col3:
        st.metric("Marital Status", client_profile["marital_status"])
    with col4:
        st.metric("Location", client_profile["location"])
    
    if client_profile["income"]:
        st.metric("Annual Income", f"${client_profile['income']:,}")

def run_analysis_streaming():
    """Run the analysis with real-time streaming updates"""
    
    # Initialize session state for tracking progress
    if "analysis_started" not in st.session_state:
        st.session_state.analysis_started = False
    if "current_step" not in st.session_state:
        st.session_state.current_step = 0
    if "results" not in st.session_state:
        st.session_state.results = {}
    if "status" not in st.session_state:
        st.session_state.status = {}
    
    # Analysis steps
    steps = [
        "Ingestion & Validation",
        "Entity Extraction", 
        "Financial Snapshot",
        "Cash Flow Analysis",
        "Debt & Amortization",
        "Investments & Allocation",
        "Goals & Funding",
        "Tax Analysis",
        "Risk & Insurance",
        "Compliance & Limits",
        "Recommendation Engine",
        "Report Assembly",
        "Visualization"
    ]
    
    if not st.session_state.analysis_started:
        if st.button("🚀 Start Wealth Management Analysis", type="primary", use_container_width=True):
            st.session_state.analysis_started = True
            st.session_state.current_step = 0
            st.session_state.results = {}
            st.session_state.status = {}
            st.rerun()
    
    if st.session_state.analysis_started:
        # Display progress
        st.markdown("### 📊 Analysis Progress")
        
        # Progress bar
        progress = st.progress(0)
        progress_value = st.session_state.current_step / len(steps)  # This gives 0.0 to 1.0
        progress.progress(progress_value)
        
        # Current step indicator
        if st.session_state.current_step < len(steps):
            current_step_name = steps[st.session_state.current_step]
            st.info(f"🔄 Currently running: **{current_step_name}**")
        
        # Step status display
        st.markdown("#### 📋 Step Status")
        
        for i, step in enumerate(steps):
            if i < st.session_state.current_step:
                # Completed step
                st.markdown(f"✅ **{step}** - Completed", help="This step has finished successfully")
            elif i == st.session_state.current_step:
                # Current step
                st.markdown(f"🔄 **{step}** - Running...", help="This step is currently executing")
            else:
                # Pending step
                st.markdown(f"⏳ **{step}** - Pending", help="This step is waiting to run")
        
        # Remove simulation; direct users to real-time app
        st.info("This demo used to simulate results. For real-time, API-driven outputs, run `streamlit run streamlit_real_time.py`.")
        
        # Display results when analysis is complete
        if st.session_state.current_step >= len(steps):
            st.success("🎉 Analysis Complete!")
            display_final_results()

def display_final_results():
    """Display the final analysis results"""
    st.markdown("### 📈 Analysis Results")
    
    # Create tabs for different result categories
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Financial Summary", "🎯 Recommendations", "📋 Detailed Results", "📋 Executive Summary", "📁 Export"])
    
    with tab1:
        st.markdown("#### 💰 Financial Overview")
        
        st.info("Metrics will be shown in the real-time app once live analysis completes.")
        
        # Create columns for charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### 💰 Investment Allocation")
            # Investment allocation pie chart - matching your image (1).png
            investment_data = {
                "Category": ["401k", "Taxable", "Roth IRA", "529 Plan", "HSA"],
                "Amount": [118000, 51500, 29500, 7800, 6800],
                "Percentage": [55.3, 24.1, 13.8, 3.63, 3.16]
            }
            
            df_investment = pd.DataFrame(investment_data)
            client_name_for_titles = "Client"
            fig_investment = px.pie(df_investment, values="Amount", names="Category", 
                                  title=f"{client_name_for_titles} Investment Allocation",
                                  color_discrete_sequence=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd'])
            fig_investment.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_investment, use_container_width=True)
        
        with col2:
            st.markdown("##### 🎯 Financial Goal Progress")
            # Goal progress horizontal bar chart - matching your image.png
            goal_data = {
                "Goals (Priority)": ["P1: Emergency Fund", "P2: Retirement", "P3: Kitchen Renovation", "P4: College Fund", "P5: Annual Travel"],
                "Current": [26000, 118000, 0, 6000, 5000],
                "Target": [36000, 1800000, 30000, 120000, 5000],
                "Complete %": [73.6, 6.6, 0.0, 5.2, 100.0]
            }
            
            df_goals = pd.DataFrame(goal_data)
            fig_goals = px.bar(df_goals, x="Complete %", y="Goals (Priority)", 
                              orientation='h', title="Financial Goal Progress",
                              color="Complete %", color_continuous_scale="Viridis")
            fig_goals.update_layout(xaxis_title="Complete %", yaxis_title="Goals")
            st.plotly_chart(fig_goals, use_container_width=True)
        
        # Net Worth Waterfall Chart - matching your image (2).png
        st.markdown("##### 📊 Net Worth Breakdown")
        waterfall_data = {
            "Category": ["Total Assets", "Mortgage", "Auto Loan", "Student Loan", "Net Worth"],
            "Amount": [1017000, -588000, -21000, -12000, 398000],
            "Color": ["green", "red", "red", "red", "green"]
        }
        
        df_waterfall = pd.DataFrame(waterfall_data)
        fig_waterfall = px.bar(df_waterfall, x="Category", y="Amount", 
                              title=f"{client_name_for_titles} Net Worth",
                              color="Color", color_discrete_map={"green": "#2ca02c", "red": "#d62728"})
        fig_waterfall.update_layout(yaxis_title="Amount ($)", showlegend=False)
        st.plotly_chart(fig_waterfall, use_container_width=True)
        
        # Cash Flow Analysis
        st.markdown("##### 💸 Monthly Cash Flow Analysis")
        cash_flow_data = {
            "Category": ["Income", "Housing", "Transportation", "Food", "Utilities", "Insurance", "Entertainment", "Savings", "Net Cash Flow"],
            "Amount": [12083, -3500, -800, -600, -300, -400, -300, -1583, 4400]
        }
        
        df_cash_flow = pd.DataFrame(cash_flow_data)
        fig_cash_flow = px.bar(df_cash_flow, x="Category", y="Amount", 
                              title="Monthly Cash Flow Breakdown",
                              color="Amount", color_continuous_scale="RdYlGn")
        fig_cash_flow.update_layout(xaxis_title="Category", yaxis_title="Amount ($)")
        st.plotly_chart(fig_cash_flow, use_container_width=True)
    
    with tab2:
        st.markdown("#### 🎯 Strategic Recommendations & Action Plan")
        st.markdown("### 🎯 Strategic Plan — Step-by-Step Playbook")
        st.info("Below is a detailed, actionable sequence organized by phases, priorities, and cadence. Each step includes what to do, how much, when, and how to track it.")
        

    
    with tab3:
        st.markdown("#### 🎯 Strategic Recommendations & Action Plan")
        
        # Prefer dynamic output when available
        dynamic_reco = None
        if "results" in st.session_state:
            for key in ("recommendation_engine", "action_plan"):
                result = st.session_state.results.get(key)
                if result and result.get("status") == "success":
                    if isinstance(result, dict) and "result" in result and isinstance(result["result"], dict):
                        dynamic_reco = result["result"].get("text") or result["result"].get("summary")
                    if not dynamic_reco and "text" in result:
                        dynamic_reco = result.get("text")
                    break
        
        if dynamic_reco:
            st.success(dynamic_reco)
        else:
            st.info("Recommendations will appear here in the real-time app after the Recommendation Engine step completes.")
    
    with tab4:
        st.markdown("#### 📋 Executive Summary")
        
        dynamic_summary = None
        if "results" in st.session_state:
            for key in ("report_assembly", "executive_summary"):
                result = st.session_state.results.get(key)
                if result and result.get("status") == "success":
                    if isinstance(result, dict) and "result" in result and isinstance(result["result"], dict):
                        dynamic_summary = result["result"].get("text") or result["result"].get("summary")
                    if not dynamic_summary and "text" in result:
                        dynamic_summary = result.get("text")
                    break
        
        if dynamic_summary:
            st.markdown(dynamic_summary)
        else:
            st.info("Executive summary will appear here in the real-time app after the Report Assembly step completes.")
        
        # Financial Position Analysis (demo)
        st.markdown("#### **Net Worth Breakdown - Assets vs Liabilities Analysis**")
        st.markdown("##### **Financial Position Analysis**")
        
        st.markdown("**Current Financial Snapshot**")
        st.markdown("")
        
        # Asset Allocation & Investment Strategy
        st.markdown("##### **Asset Allocation & Investment Strategy**")
        st.markdown("**Investment Portfolio Allocation - Account Types and Asset Classes**")
        st.markdown("""
        Alex's investment strategy reflects moderate risk tolerance with appropriate diversification across account types and asset classes. The 401(k) comprises 55.3% of investment assets at $94,500, maximizing employer matching with Coastal Health Systems' 100% match on first 4% of salary. The Roth IRA balance of $23,500 provides tax-free growth potential, while the $41,200 taxable brokerage account offers flexibility for medium-term goals.
        
        Asset allocation skews appropriately equity-heavy with approximately 75% in domestic and international stocks, 20% in fixed income, and 5% in target-date funds through the 529 plan. The portfolio demonstrates cost-conscious investing through Vanguard and iShares low-cost index funds, though the $5,125 Apple position exceeds ideal single-stock concentration limits.
        """)
        
        # Debt Management Assessment
        st.markdown("##### **Debt Management Assessment**")
        st.markdown("")
        
        # Tax Optimization Strategy
        st.markdown("#### **Tax Optimization Strategy**")
        st.markdown("##### **Current Tax Efficiency Analysis**")
        st.markdown("""
        Filing jointly in California, the Parkers face significant state and federal tax exposure on their $222,000 household income. Their current tax efficiency score of 75% indicates strong utilization of pre-tax and Roth vehicles, though opportunities exist for additional optimization.
        
        Alex maximizes 401(k) contributions at approximately 6% of salary, capturing full employer matching while the HSA receives $1,000 employer contribution. The family's standard deduction approach appears appropriate given California's limited state and local tax deduction, though mortgage interest and property tax itemization analysis should be evaluated annually.
        """)
        
        st.markdown("##### **Recommended Tax Strategies**")
        st.markdown("**Immediate Actions (2025):**")
        st.markdown("""
        • Increase 401(k) contribution to maximum $23,000 (current ~$10,320 based on 6% of $172,000 total comp)
        • Maximize HSA contributions to $4,550 family limit (currently under-utilized)
        • Implement tax-loss harvesting in taxable account quarterly
        """)
        
        st.markdown("**Medium-term Optimization (2026-2027):**")
        st.markdown("""
        • Consider Roth IRA conversion ladder during potential income gaps
        • Evaluate ESPP participation tax implications with 15% discount
        • Implement charitable giving strategies if philanthropic goals emerge
        """)
        
        # Risk Management & Insurance Review
        st.markdown("#### **Risk Management & Insurance Review**")
        st.markdown("##### **Current Coverage Assessment**")
        st.markdown("""
        The family maintains appropriate life insurance coverage with $750,000 on Alex and $500,000 on his partner, totaling $58.50 monthly premiums. This coverage provides approximately 4.5x Alex's income and 9.6x partner's income, adequate for family protection during child-rearing years.
        
        Health insurance through Coastal Health Systems PPO with HSA eligibility provides comprehensive medical coverage. Property insurance through homeowners and auto policies protects major assets, though specific coverage limits require annual review.
        """)
        
        st.markdown("##### **Risk Mitigation Recommendations**")
        st.markdown("**Critical Vulnerability: Emergency Fund Gap**")
        st.markdown("""
        Current liquid savings of $26,500 fall $9,500 short of the $36,000 target, representing 4.2 months of essential expenses. The family should prioritize emergency fund completion before aggressive investment contributions.
        """)
        
        st.markdown("**Insurance Optimization Opportunities:**")
        st.markdown("""
        • Evaluate disability insurance coverage for both earners
        • Consider umbrella policy given net worth approaching $400,000
        • Review homeowner's coverage limits against current $820,000 valuation
        """)
        
        # Compliance & Regulatory Considerations
        st.markdown("#### **Compliance & Regulatory Considerations**")
        st.markdown("##### **Retirement Plan Compliance**")
        st.markdown("""
        Alex's 401(k) contributions remain well within annual limits, though maximizing employer matching requires strategic increase. HSA triple tax advantage remains underutilized with current $1,000 employer contribution against $4,550 family limit.
        """)
        
        st.markdown("##### **Investment Account Considerations**")
        st.markdown("""
        The taxable brokerage account requires attention to wash sale rules during tax-loss harvesting implementation. The 529 plan benefits from California tax deduction on contributions up to certain limits, warranting increased contributions for Mia's future education costs.
        """)
        
        st.markdown("#### **Financial Goals Progress Tracking**")
        
        # Document Footer
        st.markdown("---")
        st.markdown("")
    
    with tab5:
        st.markdown("#### 📁 Export Results")
        
        # Create columns for different export options
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### 📊 Data Export")
            
            # Create downloadable JSON
            results_json = json.dumps(st.session_state.results, indent=2)
            st.download_button(
                label="📥 Download Results (JSON)",
                data=results_json,
                file_name=f"wealth_management_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
        
        with col2:
            st.markdown("##### 📄 Document Export")
            
            # Create comprehensive report for PDF/DOC conversion
            comprehensive_report = f"""
# Wealth Management Analysis Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Executive Summary
This comprehensive wealth management analysis provides a strategic roadmap tailored to the selected client's financial future.

## Financial Metrics
- Net Worth: $398,000
- Total Assets: $1,017,000
- Total Liabilities: $621,000
- Debt-to-Income Ratio: 28%

## Investment Allocation
- 401(k): 55.3% ($118,000)
- Taxable: 24.1% ($51,500)
- Roth IRA: 13.8% ($29,500)
- 529 Plan: 3.63% ($7,800)
- HSA: 3.16% ($6,800)

## Strategic Recommendations
Please refer to the Executive Summary tab for detailed action plans.
"""
            
            # PDF Export (using HTML that can be converted to PDF)
            st.download_button(
                label="📄 Download as HTML (Convert to PDF)",
                data=comprehensive_report,
                file_name=f"wealth_management_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                mime="text/html"
            )
            
            # DOC Export (using rich text format)
            st.download_button(
                label="📝 Download as Rich Text (Convert to DOC)",
                data=comprehensive_report,
                file_name=f"wealth_management_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.rtf",
                mime="text/rtf"
            )
        
        st.markdown("---")
        st.markdown("##### 💡 Export Tips")
        st.info("""
        • **JSON**: Use for data analysis or importing into other systems
        • **HTML**: Open in browser and use 'Print to PDF' for professional PDFs
        • **Rich Text**: Open in Word/LibreOffice and save as DOC/DOCX
        • **For PDF**: Download HTML → Open in browser → Ctrl+P → Save as PDF
        • **For DOC**: Download Rich Text → Open in Word → Save as DOCX
        """)

def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<h1 class="main-header">💰 Multi-Agent Wealth Management System</h1>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🔧 System Status")
        
        # Check environment
        try:
            from dotenv import load_dotenv
            load_dotenv()
            
            api_key = os.getenv('GEMINI_API_KEY')
            if api_key and api_key != "your_gemini_api_key_here":
                st.success("✅ Gemini API Key: Configured")
                st.info(f"Key: {api_key[:10]}...")
            else:
                st.error("❌ Gemini API Key: Not configured")
                st.info("Create .env file with GEMINI_API_KEY")
        except Exception as e:
            st.error(f"❌ Environment Error: {str(e)}")
        
        st.markdown("### 📊 Data Source")
        csv_file = config.DATA_FILE
        if os.path.exists(csv_file):
            st.success(f"✅ CSV File: {csv_file}")
            file_size = os.path.getsize(csv_file) / 1024  # KB
            st.info(f"Size: {file_size:.1f} KB")
        else:
            st.error(f"❌ CSV File: {csv_file} not found")
        
        st.markdown("### 🚀 Quick Actions")
        if st.button("🔄 Refresh Status"):
            st.rerun()
        
        if st.button("🧹 Clear Results"):
            st.session_state.analysis_started = False
            st.session_state.current_step = 0
            st.session_state.results = {}
            st.session_state.status = {}
            st.rerun()
    
    # Main content
    try:
        # Load client data
        data_result = load_client_data()
        
        if data_result is None:
            st.error("Failed to load client data. Please check the CSV file.")
            return
        
        df, client_profile = data_result
        
        # Display client profile
        display_client_profile(client_profile)
        
        # Data preview
        with st.expander("📋 Raw Data Preview"):
            st.dataframe(df.head(10))
            st.info(f"Total rows: {len(df)}")
        
        # Analysis section
        st.markdown("---")
        st.markdown("### 🔍 Wealth Management Analysis")
        
        # Run analysis with streaming
        run_analysis_streaming()
        
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        st.exception(e)

if __name__ == "__main__":
    main()
