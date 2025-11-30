"""
Context Management
Handles Session, State, and Memory services for the baseball analyst system

Components:
- SessionService: Manages conversation threads
- MemoryService: Long-term knowledge storage
- Automatic memory saving callbacks
"""
from google.adk.apps import App, ResumabilityConfig
from google.adk.sessions import InMemorySessionService
from google.adk.memory import InMemoryMemoryService
from google.adk.tools.preload_memory_tool import PreloadMemoryTool
from google.adk.runners import Runner
# from google.adk.plugins.logging_plugin import LoggingPlugin  # <---- 1. Import the Plugin
from pprint import pprint
from baseball_analyst.agents import create_root_agent
from baseball_analyst.callbacks import LoggingPlugin  # Custom plugin location


# ============================================================================
# SESSION SERVICE (Conversation Threads)
# ============================================================================

def create_session_service(service_type: str = "memory") -> InMemorySessionService:
    """Create SessionService for managing conversation threads.
    
    Args:
        service_type: "memory" for development (default)
        
    Returns:
        SessionService instance
    """
    print("Creating Session Service...")
    if service_type == "memory":
        return InMemorySessionService()
    else:
        raise ValueError(f"Unknown service type: {service_type}")


# ============================================================================
# MEMORY SERVICE (Long-term Knowledge)
# ============================================================================

def create_memory_service(service_type: str = "memory") -> InMemoryMemoryService:
    """Create MemoryService for long-term knowledge storage.
    
    Args:
        service_type: "memory" for development (default)
        
    Returns:
        MemoryService instance
    """
    print("Creating Memory Service...")
    if service_type == "memory":
        return InMemoryMemoryService()
    else:
        raise ValueError(f"Unknown service type: {service_type}")


# ============================================================================
# MEMORY TOOLS
# ============================================================================

# PreloadMemoryTool - Automatically loads memory before each turn
preload_memory_tool = PreloadMemoryTool()


# ============================================================================
# CALLBACKS (Auto-save to Memory)
# ============================================================================

async def auto_save_to_memory(callback_context):
    """Callback to automatically save session to memory after each agent turn.
    
    This ensures conversations are persisted to long-term memory without
    manual intervention.
    
    Args:
        callback_context: ADK callback context (provided automatically)
    """
    print("✅ auto_save_to_memor()")
    print(f"callback_context: \n {callback_context}")
    print()

    try:
        await callback_context._invocation_context.memory_service.add_session_to_memory(
            callback_context._invocation_context.session
        )
    except Exception as e:
        print(f"Warning: Failed to save to memory: {e}")


# ============================================================================
# RUNNER FACTORY
# ============================================================================

def create_runner(app_name: str = "BaseballAnalyst",
                 agent = None,
                 enable_memory: bool = True,
                 enable_auto_save: bool = True):
    """Create Runner with Session and Memory services.

    Args:
        app_name: Application name (default: "BaseballAnalyst")
        agent: Root agent to run (optional - defaults to root_agent from agents_adk)
        enable_memory: Whether to enable memory service
        enable_auto_save: Whether to auto-save sessions to memory

    Returns:
        Configured Runner instance
    """
    # Import and instantiate root_agent if not provided
    if agent is None:
        root_agent = create_root_agent()
        print(f"Using default root_agent from agents_adk")
        print("✅ ROOT AGENT created!")
        
    # Wrap the agent in a resumable app - THIS IS THE KEY FOR LONG-RUNNING OPERATIONS!
    app = App(
        name=app_name,
        root_agent=root_agent,
        resumability_config=ResumabilityConfig(is_resumable=True),
        plugins=[LoggingPlugin('baseball')] # <---- 2. Add the Plugin here
    )
    print("✅ Resumable APP created!")
    
    # Create services
    print(f"Creating Runner for app '{app_name}'...agent: {root_agent.name}")
    session_service = create_session_service()
    memory_service = create_memory_service() if enable_memory else None

    # Optionally attach auto-save callback
    if enable_auto_save and enable_memory and hasattr(root_agent, 'after_agent_callback'):
        print("root_agent callback")
        if root_agent.after_agent_callback is None:
            print("root_agent callback - SET TO AUTO_save_to_memory")
            root_agent.after_agent_callback = auto_save_to_memory

    # Create runner
    runner = Runner(
        app=app,
        agent=agent,
        session_service=session_service,
        memory_service=memory_service
    )
    print(f"Runner created. Memory enabled: {enable_memory}, Auto-save: {enable_auto_save}")
    return runner


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

async def run_query(runner: Runner, 
                    query: str, 
                    user_id: str = "default_user",
                    session_id: str = "default_session"):
    """Run a single query through the runner.
    
    Args:
        runner: Runner instance
        query: User query text
        user_id: User identifier
        session_id: Session identifier
        
    Returns:
        Final agent response text
    """
    from google.genai import types
    print(f"context_runner.run_query() : " \
          f"     user : '{user_id}'    session: '{session_id} "
          f"     query: '{query}'")
  
    # Create or get session
    session_service = runner.session_service
    try:
        session = await session_service.create_session(
            app_name=runner.app_name,
            user_id=user_id,
            session_id=session_id
        )
    except:
        session = await session_service.get_session(
            app_name=runner.app_name,
            user_id=user_id,
            session_id=session_id
        )
    
    # Create content
    content = types.Content(role='user', parts=[types.Part(text=query)])
    
    # Run query and collect response
    final_response = None
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session.id,
        new_message=content
    ):
        # print(f"\nRunning query for user '{user_id}' in session '{session_id}'..."),
        # print("="*150)
        # print(f"Event: ")
        # print(f"{event}")
        # print("="*150, '\n')
              
        # if event.is_final_response() and event.content and event.content.parts:
            # show_query_results(event)  # Show any function call results
        if event.is_final_response() :
            print("=*"*75)
            print(f" Event: Response:  is_final_response()  {event.is_final_response()}")
            # print(f" Content: {event.content.parts[0].text}")
            if event.content and event.content.parts[-1]:
                print(f" Content: {event.content.parts[-1]}")
                final_response = get_final_results(event)
                print(f"\n\n Final Response: {final_response}")
            print("=*"*75)
    return final_response


def get_final_results(response):
    # Check if the response contains a valid function call result from the code executor
    final_response = "No valid response found."
    if (response.content.parts) and (response.content.parts[0]) :
        if  (response.content.parts[0].function_response) and (response.content.parts[0].function_response.response):
            response_code = response.content.parts[0].function_response.response
            if "result" in response_code and response_code["result"]:
                final_response = response.content.parts[0].function_response.response['result']
                # print(f"\n\nGenerated Response :\n ", response_code["result"])
        elif (response.content.parts[0].text):
            final_response = response.content.parts[0].text 
        else:
            pass
    return final_response
            


async def run_conversation(runner: Runner, queries: list,
                          user_id: str = "default_user",
                          session_id: str = "default_session"):
    """Run multiple queries in the same conversation session.
    
    Args:
        runner: Runner instance
        queries: List of query strings
        user_id: User identifier
        session_id: Session identifier
        
    Returns:
        List of responses
    """
    responses = []
    
    for query in queries:
        print(f"\nUser > {query}")
        response = await run_query(runner, query, user_id, session_id)
        print(f"Agent > {response}")
        responses.append(response)
    
    return responses


# ============================================================================
# STATE MANAGEMENT HELPERS
# ============================================================================

def get_state_value(session, key: str, default=None):
    """Get value from session state.
    
    Args:
        session: Session object
        key: State key
        default: Default value if key not found
        
    Returns:
        State value or default
    """
    return session.state.get(key, default)


def set_state_value(tool_context, key: str, value):
    """Set value in session state (use in tools).
    
    Args:
        tool_context: ToolContext from tool
        key: State key (e.g., "user:preference")
        value: Value to store
    """
    tool_context.state[key] = value
