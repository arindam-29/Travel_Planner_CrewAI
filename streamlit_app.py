from crewai import Crew, LLM
from trip_agents import TripAgents, StreamToExpander
from trip_tasks import TripTasks
import streamlit as st
import datetime
import sys
from langchain_openai import OpenAI

st.set_page_config(page_icon="🛫", layout="wide")


def icon(emoji: str):
    """Shows an emoji as a Notion-style page icon."""
    st.write(
        f'<span style="font-size: 78px; line-height: 1">{emoji}</span>',
        unsafe_allow_html=True,
    )


class TripCrew:

    def __init__(self, origin, cities, date_range, interests):
        self.cities = cities
        self.origin = origin
        self.interests = interests
        # Convert date_range to string format for better handling
        self.date_range = f"{date_range[0].strftime('%Y-%m-%d')} to {date_range[1].strftime('%Y-%m-%d')}"
        self.output_placeholder = st.empty()
        self.llm = LLM(model="gemini/gemini-2.0-flash")
        # self.llm = OpenAI(
        #     temperature=0.7,
        #     model_name="gpt-4",
        # )
        # self.llm = LLM(
        # model="groq/llama-3.2-90b-text-preview",
        #     temperature=0.7
        # )

    def run(self):
        try:
            agents = TripAgents(llm=self.llm)
            tasks = TripTasks()

            city_selector_agent = agents.city_selection_agent()
            local_expert_agent = agents.local_expert()
            travel_concierge_agent = agents.travel_concierge()

            identify_task = tasks.identify_task(
                city_selector_agent,
                self.origin,
                self.cities,
                self.interests,
                self.date_range
            )

            gather_task = tasks.gather_task(
                local_expert_agent,
                self.origin,
                self.interests,
                self.date_range
            )

            plan_task = tasks.plan_task(
                travel_concierge_agent,
                self.origin,
                self.interests,
                self.date_range
            )

            crew = Crew(
                agents=[
                    city_selector_agent, local_expert_agent, travel_concierge_agent
                ],
                tasks=[identify_task, gather_task, plan_task],
                verbose=True
            )

            result = crew.kickoff()
            self.output_placeholder.markdown(result)
            return result
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
            return None


if __name__ == "__main__":
    icon("👩🏻‍💼 VoyAIger")

    st.subheader("An AI Agent for your Next Level Vacation and Trip Planning ✈️ !!!!",
                 divider="rainbow", anchor=False)

    import datetime

    today = datetime.datetime.now().date()
    to_date = today + datetime.timedelta(days=10)

    with st.sidebar:
        st.header("Enter your trip details")
        with st.form("my_form"):
            location = st.text_input(
                "Where are you located?", placeholder="Boston, MA")
            cities = st.text_input(
                "Place are you interested to visit?", placeholder="New York City, NY")
            date_range = st.date_input(
                "Date range of your trip?",
                min_value=today,
                value=(today, to_date), 
                format="MM/DD/YYYY",
            )
            interests = st.text_area("Enter details of your trip:",
                                     placeholder="2 adults who love eating, site seeing, and exploring culture.")

            submitted = st.form_submit_button("Submit")

        st.divider()

        # Credits to joaomdmoura/CrewAI for the code: https://github.com/joaomdmoura/crewAI
        st.sidebar.markdown(
        """
        Created using Crewai - An open-source framework to build multi-agent systems powered by LLMs.
        """,
            unsafe_allow_html=True
        )

        st.sidebar.info("Click to visit GitHub repo") #, icon="👇")
        st.sidebar.markdown(
            """
        <a href="https://github.com/joaomdmoura/crewAI" target="_blank">
            <img src="https://miro.medium.com/v2/resize:fit:1400/0*-7HC-GJCxjn-Dm7i.png" alt="CrewAI Logo" style="width:100px;"/>
        </a>
        """,
            unsafe_allow_html=True
        )


if submitted:
    with st.status("🤖 **Agents at work...**", state="running", expanded=True) as status:
        with st.container(height=500, border=False):
            sys.stdout = StreamToExpander(st)
            trip_crew = TripCrew(location, cities, date_range, interests)
            result = trip_crew.run()
        status.update(label="✅ Your Amazing Vacation Plan Ready!",
                      state="complete", expanded=False)

    st.subheader("Here is your Trip Details: ", anchor=False, divider="rainbow")
    st.markdown(result)
