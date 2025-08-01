import streamlit as st
import openai
import os
from dotenv import load_dotenv
from analysis import analyze
from download import download_data

# Initialize session state
if 'page' not in st.session_state:
    st.session_state.page = "input"

if 'res' not in st.session_state:
    st.session_state.res = ""

# Page configuration
st.set_page_config(
    page_title="Finance Buddy",
    page_icon="💰",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    .sub-header {
        font-size: 1.5rem;
        color: #2c3e50;
        margin-bottom: 1rem;
    }
    
    .fade-in {
        animation: fadeIn 1s ease-in;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .stButton > button {
        background-color: #1f77b4;
        color: white;
        border-radius: 10px;
        padding: 10px 20px;
        font-weight: bold;
        border: none;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background-color: #1565c0;
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    
    .number-input {
        border-radius: 8px;
        border: 2px solid #e0e0e0;
        padding: 8px;
        transition: border-color 0.3s ease;
    }
    
    .number-input:focus {
        border-color: #1f77b4;
        box-shadow: 0 0 0 2px rgba(31, 119, 180, 0.2);
    }
</style>
""", unsafe_allow_html=True)

def greet_based_on_time():
    """Return a greeting based on the current time"""
    import datetime
    current_hour = datetime.datetime.now().hour
    
    if 5 <= current_hour < 12:
        return "Good morning! 🌅"
    elif 12 <= current_hour < 17:
        return "Good afternoon! ☀️"
    elif 17 <= current_hour < 21:
        return "Good evening! 🌆"
    else:
        return "Good night! 🌙"

def create_prompt(budget: dict):
    """Create a detailed prompt for the AI based on budget data"""
    total_budget = sum(budget.values())
    
    prompt = f"""
    As a financial advisor, analyze this monthly budget breakdown and provide personalized advice:
    
    Budget Breakdown:
    - Food: ${budget['Food']}
    - Groceries: ${budget['Grocery']}
    - Utilities: ${budget['Utilities']}
    - Rent: ${budget['Rent']}
    - Mobile: ${budget['Mobile']}
    - Social activities: ${budget['Social']}
    
    Total Monthly Budget: ${total_budget}
    
    Please provide:
    1. A brief analysis of the budget allocation
    2. Two specific financial challenges tailored to this budget
    3. Practical tips for each challenge
    4. A motivational message about financial wellness
    
    Format your response as JSON with these keys:
    - "analysis": brief budget analysis
    - "challenge1_text": first challenge description
    - "challenge1_hints": tips for first challenge
    - "challenge2_text": second challenge description
    - "challenge2_hints": tips for second challenge
    - "motivation": motivational message
    """
    return prompt

def show_output_page():
    st.markdown(f"<h1 class='main-header'>{greet_based_on_time()} Welcome to Finance Buddy! 💰</h1>", unsafe_allow_html=True)
    
    # Parse the AI response
    try:
        import json
        data = json.loads(st.session_state.res)
    except:
        # Fallback if JSON parsing fails
        data = {
            "analysis": st.session_state.res,
            "challenge1_text": "Start tracking your daily expenses",
            "challenge1_hints": "Use a budgeting app or spreadsheet",
            "challenge2_text": "Try to save 10% of your income",
            "challenge2_hints": "Set up automatic transfers to savings",
            "motivation": "Every small step counts towards your financial goals!"
        }
    
    # Display analysis with fade-in effect
    st.markdown(
        f"""
        <div class="fade-in" style="background-color: #f8f9fa; padding: 20px; border-radius: 10px; margin-bottom: 20px;">
            <h3 class="sub-header">📊 Budget Analysis</h3>
            <p>{data["analysis"]}</p>
        </div>
        """, unsafe_allow_html=True
    )
    
    # Display motivational message
    st.markdown(
        f"""
        <div class="fade-in" style="background-color: #e8f5e8; padding: 15px; border-radius: 10px; margin-bottom: 20px;">
            <h3 class="sub-header">💪 Motivation</h3>
            <p>{data["motivation"]}</p>
        </div>
        """, unsafe_allow_html=True
    )
    
    # Challenge 1 with fade-in effect
    st.markdown(
        f"""
        <div class="fade-in" style="padding: 10px; border-radius: 5px;">
            <h3>💡 Challenge 1</h3>
            <p>{data["challenge1_text"]}</p>
            <div style="background-color: #808080; padding: 10px; border-radius: 5px;">
                <strong>Hints:</strong> {data["challenge1_hints"]}
            </div>
        </div>
        """, unsafe_allow_html=True
    )

    # Challenge 2 with fade-in effect
    st.markdown(
        f"""
        <div class="fade-in" style="padding: 10px; border-radius: 5px;">
            <h3>💡 Challenge 2</h3>
            <p>{data["challenge2_text"]}</p>
            <div style="background-color: #808080; padding: 10px; border-radius: 5px;">
                <strong>Hints:</strong> {data["challenge2_hints"]}
            </div>
        </div>
        """, unsafe_allow_html=True
    )

    # Go back button
    if st.button("Go Back"):
        st.session_state.page = "input"  # Update the page state to return to the input page


def show_home_page():
    st.markdown("## How much can you spend next month?")

    # Arrange inputs into two balanced columns
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Basic Expenses")

        st.write("Food")
        food = st.number_input('', key='food_id', min_value=5, label_visibility="collapsed")

        st.write("Utilities")
        utility = st.number_input('', key='utility_id', min_value=5, label_visibility="collapsed")

        st.write("Mobile")
        mobile = st.number_input('', key='mobile_id', min_value=5, label_visibility="collapsed")

    with col2:
        st.subheader("Living & Social")

        st.write("Groceries")
        groceries = st.number_input('', key='groceries_id', min_value=5, label_visibility="collapsed")

        st.write("Rent")
        rent = st.number_input('', key='rent_id', min_value=100, label_visibility="collapsed")

        st.write("Social activities")
        social = st.number_input('', key='social_id', min_value=5, label_visibility="collapsed")

    # "Advise Me" button to move to output page
    if st.button("Advise Me"):
        click_button(food, groceries, utility, rent, mobile, social)


def click_button(food, groceries, utility, rent, mobile, social):
    # Collect budget input data and create the prompt
    budget = {"Food": food, "Grocery": groceries, "Utilities": utility, "Rent": rent, "Mobile": mobile,
              "Social": social}
    prompt = create_prompt(budget)

    # Make the API call
    messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": f"{prompt}."}
    ]
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=messages
        )
        st.session_state.res = str(response['choices'][0]['message']['content'])
    except Exception as e:
        st.session_state.res = f"OpenAI API error: {e}"

    # Navigate to output page
    st.session_state.page = "output"


# Main Streamlit app
if __name__ == "__main__":
    load_dotenv()
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    openai.api_key = OPENAI_API_KEY
    download_data()
    analyze()

    # Show pages based on session state
    if st.session_state.page == "input":
        show_home_page()  # Display only the input page
    elif st.session_state.page == "output":
        show_output_page()  # Display only the output page 