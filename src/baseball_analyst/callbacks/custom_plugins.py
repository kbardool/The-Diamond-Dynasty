# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from __future__ import annotations
import datetime
from typing import Any
from typing import Optional
from typing import TYPE_CHECKING

from google.genai import types

from google.adk.agents.base_agent import BaseAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.events.event import Event
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.adk.plugins.base_plugin import BasePlugin

if TYPE_CHECKING:
  from google.adk.agents.invocation_context import InvocationContext

SYS_INSTRUCTION_MAX_LENGTH = 70
ARGUMENTS_MAX_LENGTH = 1000
CONTENT_MAX_LENGTH =1500
datetime_now = datetime.datetime.now

class LoggingPlugin(BasePlugin):
    """A plugin that logs important information at each callback point.

    This plugin helps printing all critical events in the console. It is not a
    replacement of existing logging in ADK. It rather helps terminal based
    debugging by showing all logs in the console, and serves as a simple demo for
    everyone to leverage when developing new plugins.

    This plugin helps users track the invocation status by logging:
    - User messages and invocation context
    - Agent execution flow
    - LLM requests and responses
    - Tool calls with arguments and results
    - Events and final responses
    - Errors during model and tool execution

    Example:
        >>> logging_plugin = LoggingPlugin()
        >>> runner = Runner(
        ...     agents=[my_agent],
        ...     # ...
        ...     plugins=[logging_plugin],
        ... )
    """

    def __init__(self, name: str = "logging_plugin"):
        """Initialize the logging plugin.

        Args:
        name: The name of the plugin instance.
        """
        super().__init__(name)

    async def on_user_message_callback(
        self,
        *,
        invocation_context: InvocationContext,
        user_message: types.Content,
    ) -> Optional[types.Content]:
        """Log user message and invocation start."""
        print(f"   ")
        self._log(f"🚀 USER MESSAGE RECEIVED")
        self._log(f"   Invocation ID: {invocation_context.invocation_id}")
        self._log(f"   Session ID: {invocation_context.session.id}")
        self._log(f"   User ID: {invocation_context.user_id}")
        self._log(f"   App Name: {invocation_context.app_name}")
        self._log(
            "   Root Agent:"
            f" {invocation_context.agent.name if hasattr(invocation_context.agent, 'name') else 'Unknown'}"
        )
        self._log(f"   User Content: {self._format_content(user_message)}")
        if invocation_context.branch:
            self._log(f"   Branch: {invocation_context.branch}")
        return None

    async def before_run_callback(
        self, *, invocation_context: InvocationContext
    ) -> Optional[types.Content]:
        """Log invocation start."""
        print(f"   ")
        self._log(f"🏃 INVOCATION STARTING")
        self._log(f"   Invocation ID: {invocation_context.invocation_id}")
        self._log(
            "   Starting Agent:"
            f" {invocation_context.agent.name if hasattr(invocation_context.agent, 'name') else 'Unknown'}"
        )
        return None

    async def on_event_callback(self,
                                *, 
                                invocation_context: InvocationContext, 
                                event: Event
    ) -> Optional[Event]:
        """Log events yielded from the runner."""
        print(f"   ")
        self._log(f"📢 EVENT YIELDED")
        self._log(f"   Event ID: {event.id}")
        self._log(f"   Invocation ID: {invocation_context.invocation_id}")        
        self._log(f"   Author: {event.author}")
        self._log(f"   Content: {self._format_content(event.content)}")
        self._log(f"   Final Response: {event.is_final_response()}")

        if event.get_function_calls():
            func_calls = [fc.name for fc in event.get_function_calls()]
            self._log(f"   Function Calls: {func_calls}")
        else:
            self._log(f"   Function Calls: {event.get_function_calls()}")
            
        if event.get_function_responses():
            func_responses = [fr.name for fr in event.get_function_responses()]
            self._log(f"   Function Responses: {func_responses}")
        else:
            self._log(f"   Function Responses: {event.get_function_responses()}")

        self._log(f"   Partial: {event.partial}")
        self._log(f"   Trailing Code Execution Result: {event.has_trailing_code_execution_result()}")
        self._log(f"   Skip Summarizations: {event.actions.skip_summarization}")
        if event.long_running_tool_ids:
            self._log(f"   Long Running Tools: {list(event.long_running_tool_ids)}")
        else:
            self._log(f"   Long Running Tools: {event.long_running_tool_ids}")
        # if (event.author == 'Scout'):
        #     print("VVV ON_EVENT_CALLBACK event_context "+"#"*150)
        #     print(f"Scout after tool event call back")
        #     print(event)
        #     print("^^^ ON_EVENT_CALLBACK event_context "+"#"*150)
        return None

    async def after_run_callback(
        self, *, invocation_context: InvocationContext
    ) -> Optional[None]:
        """Log invocation completion."""
        print()
        self._log(f"✅ INVOCATION COMPLETED")
        self._log(f"   Invocation ID: {invocation_context.invocation_id}")
        self._log(
            "   Agent:"
            f" {invocation_context.agent.name if hasattr(invocation_context.agent, 'name') else 'Unknown'}"
        )
        return None
    #-----------------------------------------
    ## Agent lifecycle callbacks
    #-----------------------------------------
    async def before_agent_callback(
        self, *, agent: BaseAgent, callback_context: CallbackContext
    ) -> Optional[types.Content]:
        """Log agent execution start."""
        print(f"   ")
        self._log(f"🤖 AGENT STARTING")
        self._log(f"   Agent Name: {callback_context.agent_name}")
        self._log(f"   Invocation ID: {callback_context.invocation_id}")
        if callback_context._invocation_context.branch:
            self._log(f"   Branch: {callback_context._invocation_context.branch}")
        return None

    async def after_agent_callback(
        self, *, agent: BaseAgent, callback_context: CallbackContext
    ) -> Optional[types.Content]:
        """Log agent execution completion."""
        print(f"   ")
        self._log(f"🤖 AGENT COMPLETED")
        self._log(f"   Agent Name: {callback_context.agent_name}")
        self._log(f"   Invocation ID: {callback_context.invocation_id}")
        current_state = callback_context.state.to_dict()
        self._log(f"   current_state: {current_state}" ) 
        # if (callback_context.agent_name == "Scout"):
        #     print("VVV AFTER_AGENT_CALLBACK Callback Context "+"#"*150)
        #     print(callback_context._state)  
        #     print()
        #     print(callback_context._invocation_context)
        #     print("^^^ AFTER_AGENT_CALLBACK Callback Context "+"#"*150)
        return None

    #---------------------------------------------------------
    ## LLM interaction callbacks
    #---------------------------------------------------------
    async def before_model_callback(
        self, 
        *, 
        callback_context: CallbackContext, 
        llm_request: LlmRequest,
        max_length: int = SYS_INSTRUCTION_MAX_LENGTH
    ) -> Optional[LlmResponse]:
        """Log LLM request before sending to model."""
        print(f"   ")
        self._log(f"🧠 LLM REQUEST")
        self._log(f"   Model: {llm_request.model or 'default'}")
        self._log(f"   Agent: {callback_context.agent_name}")
        # Log available tools
        if llm_request.tools_dict:
            tool_names = list(llm_request.tools_dict.keys())
            self._log(f"   Available Tools: {tool_names}")

        # Log system instruction if present
        if llm_request.config and llm_request.config.system_instruction:
            sys_instruction = llm_request.config.system_instruction[:max_length]
            if len(llm_request.config.system_instruction) > max_length:
                sys_instruction += "..."
            self._log(f"   System Instruction: '{sys_instruction}'")
        
        
        if llm_request.contents:
            self._log(f"   LLM Request - Contains {len(llm_request.contents)} content parts.")
            self.display_llm_request(llm_request)
        # Note: Content logging removed due to type compatibility issues
        # Users can still see content in the LLM response
        return None

       
    async def after_model_callback(
        self, *, callback_context: CallbackContext, llm_response: LlmResponse
    ) -> Optional[LlmResponse]:
        """Log LLM response after receiving from model."""
        print(f"   ")
        self._log(f"🧠 LLM RESPONSE")
        self._log(f"   Agent: {callback_context.agent_name}")

        if llm_response.error_code:
            self._log(f"   ❌ ERROR - Code: {llm_response.error_code}")
            self._log(f"   Error Message: {llm_response.error_message}")
        else:
            if llm_response.usage_metadata:
                self._log(
                "   Token Usage - Input:"
                f" {llm_response.usage_metadata.prompt_token_count}, Output:"
                f" {llm_response.usage_metadata.candidates_token_count}"
            )
            if llm_response.partial:
                self._log(f"   Partial: {llm_response.partial}")
            if llm_response.turn_complete is not None:
                self._log(f"   Turn Complete: {llm_response.turn_complete}")
            if llm_response.content:
                self._log(f"   LLM Response - Content {type(llm_response.content)} content parts.") 
                self.display_llm_response(llm_response)
        # p = types.Content
        # Log usage metadata if available

        
        return None

    def display_llm_request(self, llm_request: LlmRequest) -> str:
        """Helper method to format LLM response content for display."""
        result = "None"
        if not llm_request.contents:
            return result
        else:
            for content_id, content in enumerate(llm_request.contents,1):
                print("="*150)
                print(f"LLM Request - Content # {content_id}   Num of part: {len(content.parts)}")
                print("="*150)
                parts = []
                for part_id,part in enumerate(content.parts,1):
                    print('\n')
                    if part.text:
                        print(f"[Part # {part_id} | Text:]")  
                        print(part.text.strip())
                        parts.append(part.text.strip())
                    elif part.function_call:
                        print(f"[Part # {part_id} | Function Call: {part.function_call.name}]")
                        print(f"Function Call args: {part.function_call.args}")
                        parts.append(f"[Function Call: {part.function_call.name}]")
                    elif part.function_response:
                        print(f"[Part # {part_id} | Function Response: {part.function_response.name}]")
                        print(f"Function Response content: {part.function_response.response}")
                        parts.append(f"[Function Response: {part.function_response.name}]")                       
                    elif part.code_execution_result:
                        print(f"[Part # {part_id} | Code Execution Result:]")
                        print("[Code Execution Result]")
                        parts.append("[Code Execution Result]")
                    else:
                        print(f"[Part # {part_id} | [Other Part]")
                        parts.append("[Other Part]")
                print("\n")
            print("="*150+'\n') 
            # result=" \n ".join(parts)
            # print("LLM Response Content:", result)
        return result    

    def display_llm_response(self, llm_response: LlmResponse) -> str:   
        """Helper method to format LLM response content for display."""
        result = "None"
        print("\n"+"#"*150)
        print(llm_response)
        print("#"*150)
        if not llm_response.content:
            return result
        else:
            for content_id, content in enumerate(llm_response.content,1):
                print("\n"+"="*150)
                print(f"LLM Response - Content # {content_id} ")    
                # print(content)
                print("="*150+"\n")
                parts = []
                if content[0] == 'parts':
                    for part in content[1]:
                        print('\n')
                        if part.text:
                            print(f"[Text:]")  
                            print(part.text.strip())
                            parts.append(part.text.strip())
                        elif part.function_call:
                            print(f"[Function Call: {part.function_call.name}]")
                            print(f"Function Call args: {part.function_call.args}")
            #             parts.append(f"[Function Call: {part.function_call.name}]")
                        elif part.function_response:
                            print(f"[Function Response: {part.function_response.name}]")
                            print(f"Function Response content: {part.function_response.response}")
            #             parts.append(f"[Function Response: {part.function_response.name}]")
                        elif part.code_execution_result:
                            print("[Code Execution Result]")
            #             parts.append("[Code Execution Result]")
                        else:
                            print("[Other Part]")
                            print(part)
            #             parts.append("[Other Part]")
                else:
                    print(f"[other content]: {content[0]}")
            # result=" \n ".join(parts)
            # print("#"*150+'\n') 
        return result       
        

    async def on_model_error_callback(
        self,
        *,
        callback_context: CallbackContext,
        llm_request: LlmRequest,
        error: Exception,
    ) -> Optional[LlmResponse]:
        """Log LLM error."""
        print(f"   ")
        self._log(f"🧠 LLM ERROR")
        self._log(f"   Agent: {callback_context.agent_name}")
        self._log(f"   Error: {error}")

        return None

    #---------------------------------------------------------
    # Tool execution callbacks
    #---------------------------------------------------------
    async def before_tool_callback(
        self,
        *,
        tool: BaseTool,
        tool_args: dict[str, Any],
        tool_context: ToolContext,
    ) -> Optional[dict]:
        """Log tool execution start."""
        print(f"   ")
        self._log(f"🔧 TOOL STARTING - {tool.name}")
        # self._log(f"   Tool Name: {tool.name}")
        self._log(f"   Agent: {tool_context.agent_name}")
        self._log(f"   Function Call ID: {tool_context.function_call_id}")
        self._log(f"   Arguments: {self._format_args(tool_args)}")
        return None

    async def after_tool_callback(
        self,
        *,
        tool: BaseTool,
        tool_args: dict[str, Any],
        tool_context: ToolContext,
        result: dict,
    ) -> Optional[dict]:
        """Log tool execution completion."""
        print(f"   ")
        self._log(f"🔧 CALLED TOOL {tool.name} COMPLETED ")
        self._log(f"   Agent: {tool_context.agent_name}")
        self._log(f"   Function Call ID: {tool_context.function_call_id}")
        self._log(f"   Event Actions:  {tool_context.actions}" ) 
        self._log(f"   Result: {self._format_args(result)}")
        # if (tool.name == 'Scout'):
        #     print(f"Scout after tool call back")
        #     self._log(f"   transfer_to_agent: {tool_context.actions.transfer_to_agent} ")
        #     print("VVV Scout AFTER_TOOL_CALLBACK tool_context "+"#"*150)
        #     print(tool_context)
        #     print("^^^ Scout AFTER_TOOL_CALLBACK tool_context "+"#"*150)
            # # tool_context.actions.escalate = True
            # # return "Transferring to the parent  agent..."            
        return None

    async def on_tool_error_callback(
        self,
        *,
        tool: BaseTool,
        tool_args: dict[str, Any],
        tool_context: ToolContext,
        error: Exception,
    ) -> Optional[dict]:
        """Log tool error."""
        print(f"   ")
        self._log(f"🔧 TOOL ERROR")
        self._log(f"   Tool Name: {tool.name}")
        self._log(f"   Agent: {tool_context.agent_name}")
        self._log(f"   Function Call ID: {tool_context.function_call_id}")
        self._log(f"   Arguments: {self._format_args(tool_args)}")
        self._log(f"   Error: {error}")
        return None

    def _log(self, message: str) -> None:
        """Internal method to format and print log messages."""
        # ANSI color codes: \033[90m for grey, \033[0m to reset
        formatted_message: str = f"\033[90m[{self.name}]-{datetime_now().strftime('%d %T.%f')}: {message}\033[0m"
        print(formatted_message)

    def _format_content(
        self, content: Optional[types.Content], max_length: int = CONTENT_MAX_LENGTH
    ) -> str:
        """Format content for logging, truncating if too long."""
        if not content or not content.parts:
            return "None"

        parts = []
        for part in content.parts:
            if part.text:
                text = part.text.strip()
                if len(text) > max_length:
                    text = text[:max_length] + "..."
                parts.append(f"text: '{text}'")
            elif part.function_call:
                parts.append(f"function_call: {part.function_call.name}")
            elif part.function_response:
                parts.append(f"function_response: {part.function_response.name}")
            elif part.code_execution_result:
                parts.append("code_execution_result")
            else:
                parts.append("other_part")

        return " | ".join(parts)

    def _format_args(self, args: dict[str, Any], max_length: int = ARGUMENTS_MAX_LENGTH) -> str:
        """Format arguments dictionary for logging."""
        if not args:
            return "{}"

        formatted = str(args)
        if len(formatted) > max_length:
            formatted = formatted[:max_length] + "...}"
        return formatted