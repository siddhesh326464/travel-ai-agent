import asyncio
import os
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool import McpToolset, SseConnectionParams
from google.adk.runners import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.genai import types
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

import sys
import traceback
import nest_asyncio

nest_asyncio.apply()

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

async def main():
    try:
        remote_url = os.getenv("REMOTE_URL")

        current_date = datetime.now().strftime("%Y-%m-%d")
        mcp_toolset = McpToolset(
            connection_params=SseConnectionParams(url=remote_url)
        )

        # Initialize the agent
        my_travel_agent = LlmAgent(
            name="TravelPlanner",
            model="gemini-3-flash-preview",
            instruction=f"""Today's date is {current_date}. 
You are a travel assistant. 
IMPORTANT: The aviation API only supports REAL-TIME flights on the free plan.
1. Do NOT calculate or use future dates. 
2. Only search for flights departing TODAY ({current_date}).
3. If the user asks for 'tomorrow', explain that you can only provide real-time flight status for today.""",
            tools=await mcp_toolset.get_tools(),
        )

        session_service = InMemorySessionService()
        runner = Runner(
            agent=my_travel_agent,
            app_name="travel_app",
            session_service=session_service
        )
        
        session_id = "session_1"
        user_id = "user_1"
        
        await session_service.create_session(
            app_name="travel_app",
            user_id=user_id,
            session_id=session_id
        )

        user_query = "Find the cheapest flights from New York to Paris for today."
        
        print("-" * 30)
        print(f"User Query: {user_query}")
        print("-" * 30)

        # Run the agent
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=types.Content(role="user", parts=[types.Part(text=user_query)])
        ):
            if event.content:
                for part in event.content.parts:
                    if part.text:
                        print(part.text, end="", flush=True)
        print("\n" + "-" * 30)
    except Exception:
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
