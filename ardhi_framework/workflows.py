# workflow_system.py

import importlib
import uuid
import json  # For pretty printing dicts, simulating API payload
import sys
from types import ModuleType


# --- Configuration (Normally from a separate file/source) ---
# The CONFIGURATIONS dict provided by the user will be used in __main__.

# --- Utility for dynamic function loading ---
def get_callable(function_path_str):
    """
    Dynamically imports and returns a callable (function or class)
    given its full path string, e.g., 'my_module.my_submodule.my_function'.
    Ensures that the module is loaded/reloaded for updates if necessary.
    """
    if not function_path_str:
        return None
    module_path, function_name = function_path_str.rsplit('.', 1)
    try:
        # If module is already loaded, reload it in case of changes (dev-friendly)
        # In production, you might not reload every time.
        if module_path in sys.modules:
            module = importlib.reload(sys.modules[module_path])
        else:
            module = importlib.import_module(module_path)
        return getattr(module, function_name)
    except (ImportError, AttributeError, ValueError) as e:
        print(f"Error loading callable '{function_path_str}': {e}")
        return None


# --- Core Classes ---
class WorkflowAction:
    """Represents a user-triggerable action within a workflow node."""

    def __init__(self, config_dict):
        self.button_title = config_dict.get("button_title", "Action")
        self.action_url = config_dict.get("action_url", "")  # In a web context, could be a name for reverse lookup
        self.action_type = config_dict.get("action_type", "POST")  # e.g., GET, POST
        self.action_name = config_dict.get("action_name", "")  # e.g., 'approve_application'
        self.payload_keys = config_dict.get("payload", [])  # List of keys for expected payload data

    def __repr__(self):
        return f"<WorkflowAction: {self.button_title} ({self.action_name})>"


class WorkflowNode:
    """Represents a state or step in the workflow."""

    def __init__(self, node_id, config_dict):
        self.id = node_id
        self.type = config_dict.get("type", "task")  # e.g., 'task', 'decision', 'start', 'end'
        self.actor_role = config_dict.get("actor_role")
        self.operation_path = config_dict.get("operation")  # String path to an automatic function
        self.next_node_keys = config_dict.get("next", [])  # List of possible next node IDs
        self.staff_bar_message = config_dict.get("staff_bar_message")
        self.public_bar_message = config_dict.get("public_bar_message")
        self.actions = [WorkflowAction(act_conf) for act_conf in config_dict.get("actions", [])]

        # Dynamically load the operation function
        self.operation_func = get_callable(self.operation_path) if self.operation_path else None

    def __repr__(self):
        return f"<WorkflowNode: {self.id} (Op: {self.operation_path}, Next: {self.next_node_keys})>"


class WorkflowDefinition:
    """Holds the structure of a workflow, parsed from configuration."""

    def __init__(self, config):
        self.name = config.get("name", "UnnamedWorkflow")
        self.description = config.get("description", "")
        self.nodes = {}
        for node_id, node_config in config.get("nodes", {}).items():
            self.nodes[node_id] = WorkflowNode(node_id, node_config)

        # Determine the start node (e.g., the first one defined or one not a target of 'next')
        self.start_node_key = self._determine_start_node(config.get("nodes", {}))
        if not self.start_node_key and self.nodes:  # Fallback if heuristic fails
            self.start_node_key = list(self.nodes.keys())[0]

    def _determine_start_node(self, nodes_config):
        if not nodes_config:
            return None

        all_next_nodes = set()
        for _, node_conf in nodes_config.items():
            # Ensure 'next' is a list before extending
            next_nodes_for_current = node_conf.get("next", [])
            if isinstance(next_nodes_for_current, list):
                all_next_nodes.update(next_nodes_for_current)
            elif isinstance(next_nodes_for_current, str):  # Handle if 'next' is a single string
                all_next_nodes.add(next_nodes_for_current)

        possible_start_nodes = [
            node_id for node_id in nodes_config.keys() if node_id not in all_next_nodes
        ]

        if len(possible_start_nodes) == 1:
            return possible_start_nodes[0]
        elif possible_start_nodes:  # Multiple candidates, pick the first one defined in original config
            for node_id in nodes_config.keys():
                if node_id in possible_start_nodes:
                    return node_id

        # Fallback: if all nodes are pointed to, or no clear start, take the first defined.
        return list(nodes_config.keys())[0] if nodes_config else None

    def get_node(self, node_id):
        return self.nodes.get(node_id)

    def __repr__(self):
        return f"<WorkflowDefinition: {self.name} (Starts at: {self.start_node_key})>"


class WorkflowInstance:
    """Represents a single run of a workflow definition."""

    def __init__(self, definition: WorkflowDefinition, instance_id=None):
        self.id = instance_id or str(uuid.uuid4())
        self.definition = definition
        self.current_node_key = definition.start_node_key
        # Context stores all data related to this workflow instance
        self.context = {"instance_id": self.id, "history": [], "data": {}}
        self.status = "INITIALIZED"  # INITIALIZED, RUNNING, COMPLETED, FAILED, PAUSED

        if self.current_node_key:
            self._log_event(f"Instance created. Starting at node: {self.current_node_key}")
            self.status = "RUNNING"
        else:
            self._log_event("Instance created, but no start node defined in definition.")
            self.status = "FAILED"

    def _log_event(self, event_message):
        # In a real system, use proper logging with timestamps
        print(f"[Instance: {self.id}, Node: {self.current_node_key}, Status: {self.status}] {event_message}")
        self.context["history"].append(event_message)

    def get_current_node(self):
        if not self.current_node_key:
            return None
        return self.definition.get_node(self.current_node_key)

    def transition_to(self, next_node_key):
        current_node_id = self.current_node_key
        if not next_node_key or next_node_key == "":  # Empty string in 'next' often means end of path
            self._log_event(
                f"Transition to an empty or null node key from {current_node_id}. Considering this path completed.")
            self.status = "COMPLETED"
            self.current_node_key = None  # Explicitly mark no current node for completed path
            return

        next_node_obj = self.definition.get_node(next_node_key)
        if next_node_obj:
            self._log_event(f"Transitioning from {current_node_id} to {next_node_key}")
            self.current_node_key = next_node_key
            # Check if the new node is an end node (no operations, no actions, no further 'next')
            if not next_node_obj.operation_path and \
                    not next_node_obj.actions and \
                    (not next_node_obj.next_node_keys or next_node_obj.next_node_keys == [""]):
                self._log_event(f"Reached end node: {next_node_key}.")
                self.status = "COMPLETED"
        else:
            self._log_event(f"Transition failed: Node '{next_node_key}' not found in definition.")
            self.status = "FAILED"  # Critical error: workflow definition is inconsistent

    def get_available_actions(self):
        current_node = self.get_current_node()
        return current_node.actions if current_node else []

    def __repr__(self):
        return (f"<WorkflowInstance: {self.id} "
                f"(Node: {self.current_node_key}, Status: {self.status})>")


class WorkflowEngine:
    """Drives the execution of workflow instances based on definitions."""

    def __init__(self):
        self.definitions = {}  # name -> WorkflowDefinition
        self.instances = {}  # instance_id -> WorkflowInstance

    def load_definition(self, config):
        """Loads a workflow definition from a configuration dictionary."""
        try:
            definition = WorkflowDefinition(config)
            self.definitions[definition.name] = definition
            print(
                f"Workflow definition '{definition.name}' loaded successfully. Start node: {definition.start_node_key}")
            return definition
        except Exception as e:
            print(f"Error loading workflow definition from config '{config.get('name')}': {e}")
            return None

    def create_instance(self, workflow_name, initial_data=None):
        """Creates a new instance of a loaded workflow definition."""
        definition = self.definitions.get(workflow_name)
        if not definition:
            raise ValueError(f"Workflow definition '{workflow_name}' not found.")

        instance = WorkflowInstance(definition)
        if initial_data:  # Store any initial data in the instance's context
            instance.context["data"].update(initial_data)
        self.instances[instance.id] = instance
        instance._log_event(f"Instance created for workflow '{workflow_name}'. Initial data: {initial_data}")
        return instance

    def run_step(self, instance_id):
        """
        Runs the automatic operation of the current node for an instance,
        then checks for further automatic transitions or waits for actions.
        """
        instance = self.instances.get(instance_id)
        if not instance:
            print(f"Instance {instance_id} not found.")
            return
        if instance.status not in ["RUNNING", "INITIALIZED"]:  # Allow running from INITIALIZED
            instance._log_event(f"Instance not in a runnable state (Status: {instance.status}).")
            return

        instance.status = "RUNNING"  # Ensure it's marked as running
        current_node = instance.get_current_node()

        if not current_node:
            instance._log_event(f"Instance has no current node (already completed or failed).")
            if instance.status == "RUNNING":  # Should not happen if logic is correct
                instance.status = "FAILED"
            return

        instance._log_event(f"Processing node {current_node.id}.")
        next_node_key_from_op = None

        # 1. Execute automatic operation if defined
        if current_node.operation_func:
            try:
                instance._log_event(f"Executing operation: {current_node.operation_path}")
                # Operation function receives the instance's full context
                # and can return the next node's key or None.
                next_node_key_from_op = current_node.operation_func(instance.context)
                instance._log_event(
                    f"Operation {current_node.operation_path} executed. Suggested next node: {next_node_key_from_op}")
            except Exception as e:
                instance._log_event(f"Error executing operation {current_node.operation_path}: {e}")
                instance.status = "FAILED"
                return  # Stop processing on error
        else:
            instance._log_event(f"No automatic operation for node {current_node.id}.")

        # 2. Determine transition based on operation result or node's 'next' field
        if next_node_key_from_op:
            instance.transition_to(next_node_key_from_op)
        elif not current_node.actions:  # No operation result, and no actions to wait for
            if current_node.next_node_keys:
                if len(current_node.next_node_keys) == 1:
                    # If only one 'next' and no actions/op decision, transition automatically
                    default_next = current_node.next_node_keys[0]
                    instance._log_event(
                        f"No operation decision or actions. Auto-transitioning to default next: {default_next}")
                    instance.transition_to(default_next)
                else:
                    # Multiple 'next' but no operation to decide and no actions: ambiguous, could be an error in definition or requires a decision node type
                    instance._log_event(
                        f"Ambiguous state: Node {current_node.id} has multiple 'next' paths but no operation determined one and no actions are defined. Workflow may stall or require a 'decision' node type.")
                    instance.status = "PAUSED"  # Or FAILED, depending on strictness
            else:
                # No operation, no actions, no next_node_keys: considered an end node.
                instance._log_event(
                    f"Node {current_node.id} has no operation, actions, or next steps. Considering it an end point.")
                instance.status = "COMPLETED"
        # If there are actions, or operation didn't specify next, it waits for user trigger.
        elif current_node.actions:
            instance._log_event(f"Node {current_node.id} has actions. Waiting for user trigger.")
            instance.status = "PAUSED"  # Indicates waiting for external input

        # If transitioned and still running, recursively call run_step for the new node
        if instance.status == "RUNNING" and (
                next_node_key_from_op or (not current_node.actions and len(current_node.next_node_keys) == 1)):
            self.run_step(instance_id)  # Process the new node if it was an automatic transition

        if instance.status == "PAUSED" and current_node.actions:
            print(
                f"Instance {instance.id} is now at '{instance.current_node_key}', awaiting user action. Available actions: {[a.action_name for a in instance.get_available_actions()]}")

    def trigger_action(self, instance_id, action_name, action_payload=None):
        """Triggers a user-driven action on the instance's current node."""
        instance = self.instances.get(instance_id)
        if not instance:
            print(f"Instance {instance_id} not found.")
            return None

        # Instance should be PAUSED (waiting for action) or RUNNING (if action can interrupt)
        if instance.status not in ["PAUSED", "RUNNING"]:
            instance._log_event(f"Instance not in a state to accept actions (Status: {instance.status}).")
            return None

        current_node = instance.get_current_node()
        if not current_node:
            instance._log_event(f"Instance has no current node to perform action on.")
            instance.status = "FAILED"
            return None

        chosen_action = None
        for act_obj in current_node.actions:
            if act_obj.action_name == action_name:
                chosen_action = act_obj
                break

        if not chosen_action:
            instance._log_event(f"Action '{action_name}' not found or not available at node '{current_node.id}'.")
            return None

        instance._log_event(
            f"User triggered action '{action_name}' at node {current_node.id} with payload: {action_payload}")
        instance.status = "RUNNING"  # Mark as running while processing action

        # Action handlers should be defined like "workflows.action_handlers.<action_name>"
        action_handler_path = f"workflows.action_handlers.{chosen_action.action_name}"
        action_handler_func = get_callable(action_handler_path)

        next_node_key_from_action = None
        if action_handler_func:
            try:
                instance._log_event(f"Executing action handler: {action_handler_path}")
                # Action handler receives instance context, payload, and action config.
                # It should return the key of the next node or a special signal.
                instance.context["_current_node_id_for_handler"] = current_node.id  # For handler context
                next_node_key_from_action = action_handler_func(instance.context, action_payload or {}, chosen_action)
                del instance.context["_current_node_id_for_handler"]
                instance._log_event(
                    f"Action handler {action_handler_path} executed. Suggested next node: {next_node_key_from_action}")

                if next_node_key_from_action == "_END_WORKFLOW_":
                    instance._log_event(f"Action '{action_name}' signaled workflow end.")
                    instance.status = "COMPLETED"
                    instance.current_node_key = None  # Mark as ended
                    return instance
                elif next_node_key_from_action == "_STAY_":
                    instance._log_event(
                        f"Action '{action_name}' signaled to stay at current node. Waiting for further actions.")
                    instance.status = "PAUSED"
                    next_node_key_from_action = None  # Clear it so no transition occurs
                    # No further run_step needed if staying
                    return instance


            except Exception as e:
                instance._log_event(f"Error executing action handler {action_handler_path}: {e}")
                instance.status = "FAILED"
                return None  # Stop on error
        else:
            instance._log_event(
                f"Warning: No specific handler function found for action '{action_name}' at path '{action_handler_path}'.")
            # Fallback: if no handler, and current node has a single 'next', take it.
            # This is a basic fallback and might not always be desired.
            if len(current_node.next_node_keys) == 1 and current_node.next_node_keys[0]:
                next_node_key_from_action = current_node.next_node_keys[0]
                instance._log_event(
                    f"Defaulting to next node: {next_node_key_from_action} after unhandled action '{action_name}'.")

        if instance.status == "RUNNING":  # If not already completed/failed by handler
            if next_node_key_from_action:
                instance.transition_to(next_node_key_from_action)
                if instance.status == "RUNNING":  # If transition occurred and still running
                    self.run_step(instance_id)  # Process the new node
            elif current_node.actions:  # No transition from action, but more actions available
                instance._log_event(
                    f"Action '{action_name}' handled. Instance remains at {current_node.id} awaiting further actions.")
                instance.status = "PAUSED"
            else:  # No transition, no more actions at current node
                instance._log_event(
                    f"Action '{action_name}' handled. No explicit next step or further actions at {current_node.id}. Workflow may be stalled or completed if this is an implicit end.")
                # Check if it's an implicit end state
                if not current_node.next_node_keys or current_node.next_node_keys == [""]:
                    instance.status = "COMPLETED"
                else:
                    instance.status = "PAUSED"  # Or FAILED if definition is incomplete

        return instance

    def get_instance_summary(self, instance_id):
        instance = self.instances.get(instance_id)
        if not instance: return {"error": "Instance not found"}

        current_node_obj = instance.get_current_node()
        return {
            "instance_id": instance.id,
            "workflow_name": instance.definition.name,
            "current_node_key": instance.current_node_key,
            "status": instance.status,
            "available_actions": [act.action_name for act in instance.get_available_actions()],
            "messages": {
                "staff": current_node_obj.staff_bar_message if current_node_obj else None,
                "public": current_node_obj.public_bar_message if current_node_obj else None,
            },
            "context_data": instance.context.get("data"),
            "history_preview": instance.context.get("history", [])[-5:]  # Last 5 history events
        }


# --- Placeholder Task and Action Handler Modules/Functions ---
# These must be defined so `get_callable` can find them.
# In a real project, these would be in separate files (e.g., project/workflows/tasks.py)

# Simulate module structure for get_callable
if "workflows" not in sys.modules:
    sys.modules["workflows"] = ModuleType("workflows")
if "workflows.tasks" not in sys.modules:
    sys.modules["workflows.tasks"] = ModuleType("workflows.tasks")
    sys.modules["workflows"].tasks = sys.modules["workflows.tasks"]
if "workflows.action_handlers" not in sys.modules:
    sys.modules["workflows.action_handlers"] = ModuleType("workflows.action_handlers")
    sys.modules["workflows"].action_handlers = sys.modules["workflows.action_handlers"]


# == Operation Functions (referenced by "operation" in config) ==
def create_application_op(context):  # Corresponds to "workflows.tasks.create_application"
    app_id = f"APP-{uuid.uuid4().hex[:6].upper()}"
    context["data"]["application_id"] = app_id
    context["data"]["status_message"] = "Application shell created."
    print(f"  [Operation: create_application] Created App ID: {app_id}")
    # This operation is simple, transition determined by node's 'next' field.
    # If it needed to decide between multiple 'next' paths, it would return the chosen key.
    return None


def check_application_status_op(context):  # Corresponds to "workflows.tasks.check_application_status"
    app_id = context["data"].get("application_id", "N/A")
    context["data"]["last_check_actor"] = "LAND_ADJUDICATION_OFFICIR_BOT"  # Example
    print(f"  [Operation: check_application_status] For App ID: {app_id}. Status: Awaiting LAO input.")
    # This node has actions, so the operation likely prepares context. Returns None to wait for actions.
    return None


# Assign to the simulated module so get_callable can find them
sys.modules["workflows.tasks"].create_application = create_application_op
sys.modules["workflows.tasks"].check_application_status = check_application_status_op


# == Action Handler Functions (convention: "workflows.action_handlers.<action_name>") ==
def approve_application_handler(context, payload, action_config: WorkflowAction):
    app_id = context["data"].get("application_id", "N/A")
    current_node_id = context.get("_current_node_id_for_handler", "UnknownNode")

    print(f"  [Action Handler: approve_application] Node: {current_node_id}, App: {app_id}, Payload: {payload}")
    print(
        f"  Simulating API call: {action_config.action_type} to {action_config.action_url} with relevant payload from: {payload}")

    context["data"][f"{current_node_id}_approval_remarks"] = payload.get("remarks", "N/A")
    context["data"][f"{current_node_id}_approval_signature"] = payload.get("signature", "N/A")

    # Logic to decide next node based on current node
    if current_node_id == "APPLICATION_SUBMITTED_TO_LAND_ADMIN":
        # This node has multiple 'next' options in config. Handler must choose.
        # Let's say it always goes to AWAITING_LAO_NOTICE on approval here.
        print("  Decision: Approved at DLA, moving to AWAITING_LAO_NOTICE.")
        return "AWAITING_LAO_NOTICE"
    elif current_node_id == "RESOLVING_RAISED_CASES":
        # This node's 'next' is [""], indicating an end.
        # Approval here means resolution and workflow completion for this path.
        print("  Decision: Cases resolved and approved. Signaling workflow end.")
        return "_END_WORKFLOW_"  # Special signal to engine

    # For other nodes with a single 'next', returning None will let engine use that.
    # If multiple 'next' and no specific logic here, it's an issue.
    print(
        f"  Approval at {current_node_id} processed. Default transition will be used if singular 'next' defined for node.")
    return None


def reject_application_handler(context, payload, action_config: WorkflowAction):
    app_id = context["data"].get("application_id", "N/A")
    current_node_id = context.get("_current_node_id_for_handler", "UnknownNode")

    print(f"  [Action Handler: reject_application] Node: {current_node_id}, App: {app_id}, Payload: {payload}")
    print(f"  Simulating API call: {action_config.action_type} to {action_config.action_url} with payload: {payload}")

    context["data"][f"{current_node_id}_rejection_remarks"] = payload.get("remarks", "N/A")
    context["data"]["status_message"] = f"Application rejected at {current_node_id}."

    # Rejection often leads to a specific "rejected" state or ends the workflow.
    # This logic needs to be robust.
    if current_node_id == "AWAITING_LAO_COORDINATES":
        print("  Decision: Rejected at LAO Coordinates. Signaling workflow end for this example.")
        return "_END_WORKFLOW_"  # Example: rejection here ends the flow.

    print(f"  Rejection at {current_node_id} processed. Default transition or end.")
    return "_END_WORKFLOW_"  # Generic rejection handling for this example


# Assign to the simulated module
sys.modules["workflows.action_handlers"].approve_application = approve_application_handler
sys.modules["workflows.action_handlers"].reject_application = reject_application_handler

# --- Main Execution Example ---
if __name__ == "__main__":
    USER_CONFIGURATIONS = {  # User's provided config
        "name": "adjudication",
        "description": "adjudication workflow",
        "nodes": {
            "APPLICATION_CREATED": {
                "type": "task", "actor_role": "DLAS",
                "operation": "workflows.tasks.create_application",
                "next": ["AWAITING_LAO_COORDINATES"],
                "staff_bar_message": None, "public_bar_message": None, "actions": []
            },
            "AWAITING_LAO_COORDINATES": {
                "type": "task", "actor_role": "LAND_ADJUDICATION_OFFICER",
                "operation": "workflows.tasks.check_application_status",
                "next": ["APPLICATION_SUBMITTED_TO_LAND_ADMIN"],  # Default if action handler returns None
                "staff_bar_message": "Awaiting sectional coordinates...", "public_bar_message": None,
                "actions": [
                    {"button_title": "Approve", "action_url": "/api/v1/.../approve/", "action_type": "POST",
                     "action_name": "approve_application", "payload": ["signature", "remarks"]},
                    {"button_title": "Return", "action_url": "/api/v1/.../reject/", "action_type": "POST",
                     "action_name": "reject_application", "payload": ["signature", "remarks"]}
                ],
            },
            "APPLICATION_SUBMITTED_TO_LAND_ADMIN": {
                "type": "task", "actor_role": "DLA", "operation": None,
                "next": ["AWAITING_LAO_NOTICE", "MAIN_APPLICATION_COMPLETED"],  # Action handler must choose
                "staff_bar_message": "Application forwarded...", "public_bar_message": None,
                "actions": [
                    {"button_title": "Approve", "action_url": "/api/v1/.../approve/", "action_type": "POST",
                     "action_name": "approve_application", "payload": ["signature", "remarks"]}
                ]
            },
            "AWAITING_LAO_NOTICE": {
                "type": "task", "actor_role": "LAND_ADJUDICATION_OFFICER", "operation": None,
                "next": ["FILLING_DEMARCATION_BOOK"],
                "staff_bar_message": "Application forwarded...", "public_bar_message": None,
                "actions": [
                    {"button_title": "Approve", "action_url": "/api/v1/.../approve/", "action_type": "POST",
                     "action_name": "approve_application", "payload": ["signature", "remarks", "request_id"]}
                ]
            },
            "FILLING_DEMARCATION_BOOK": {
                "type": "task", "actor_role": "DEMARCATION_OFFICER", "operation": None,
                "next": ["AWAITING_RAISING_CASES"],
                "staff_bar_message": "Application forwarded...", "public_bar_message": None,
                "actions": [
                    {"button_title": "Approve", "action_url": "/api/v1/.../approve/", "action_type": "POST",
                     "action_name": "approve_application", "payload": ["signature", "remarks", "request_id"]}
                ]
            },
            "AWAITING_RAISING_CASES": {
                "type": "task", "actor_role": "LAND_ADJUDICATION_OFFICER", "operation": None,
                "next": ["RESOLVING_RAISED_CASES"],
                "staff_bar_message": "Application forwarded...", "public_bar_message": "Defining demarcation book...",
                "actions": [
                    {"button_title": "Approve", "action_url": "/api/v1/.../approve/", "action_type": "POST",
                     "action_name": "approve_application", "payload": ["signature", "remarks", "request_id"]}
                ]
            },
            "RESOLVING_RAISED_CASES": {
                "type": "task", "actor_role": "LAND_ADJUDICATION_OFFICER", "operation": None,
                "next": [""],  # Explicit end marker for this path
                "staff_bar_message": "Application forwarded...", "public_bar_message": None,
                "actions": [
                    {"button_title": "Approve", "action_url": "/api/v1/.../approve/", "action_type": "POST",
                     "action_name": "approve_application", "payload": ["signature", "remarks", "request_id"]}
                ]
            },
        }
    }

    engine = WorkflowEngine()
    definition = engine.load_definition(USER_CONFIGURATIONS)
    if not definition:
        print("Failed to load workflow definition. Exiting.")
        sys.exit(1)

    print("\n--- SCENARIO 1: Full Approval Path ---")
    instance1 = engine.create_instance("adjudication",
                                       initial_data={"applicant_name": "John Doe", "property_ref": "PLOT123"})

    # Initial automatic steps
    engine.run_step(instance1.id)
    print(engine.get_instance_summary(instance1.id))

    # Simulate user actions based on instance status and available actions
    path = [
        ("AWAITING_LAO_COORDINATES", "approve_application", {"signature": "LAO_SIG_1", "remarks": "Coords OK"}),
        ("APPLICATION_SUBMITTED_TO_LAND_ADMIN", "approve_application",
         {"signature": "DLA_SIG_1", "remarks": "DLA Approved"}),
        ("AWAITING_LAO_NOTICE", "approve_application",
         {"signature": "LAO_SIG_2", "remarks": "Notice OK", "request_id": "R001"}),
        ("FILLING_DEMARCATION_BOOK", "approve_application",
         {"signature": "DO_SIG_1", "remarks": "Book OK", "request_id": "R001"}),
        ("AWAITING_RAISING_CASES", "approve_application",
         {"signature": "LAO_SIG_3", "remarks": "Cases OK", "request_id": "R001"}),
        ("RESOLVING_RAISED_CASES", "approve_application",
         {"signature": "LAO_SIG_4", "remarks": "Resolved", "request_id": "R001"}),
    ]

    for expected_node, action_to_trigger, payload_for_action in path:
        summary = engine.get_instance_summary(instance1.id)
        if summary["status"] == "PAUSED" and summary["current_node_key"] == expected_node:
            if action_to_trigger in summary["available_actions"]:
                print(f"\n>>> User Action: Triggering '{action_to_trigger}' at node '{expected_node}'")
                engine.trigger_action(instance1.id, action_to_trigger, payload_for_action)
                print(engine.get_instance_summary(instance1.id))
            else:
                print(
                    f"Error: Action '{action_to_trigger}' not available at '{expected_node}'. Available: {summary['available_actions']}")
                break
        elif summary["status"] == "COMPLETED" or summary["status"] == "FAILED":
            print(f"Workflow instance {instance1.id} ended with status: {summary['status']}.")
            break
        else:  # Not paused or wrong node
            print(
                f"Error: Instance not in expected state. Expected PAUSED at {expected_node}, but is {summary['status']} at {summary['current_node_key']}")
            break

    print("\n--- SCENARIO 1 FINAL STATUS ---")
    print(engine.get_instance_summary(instance1.id))

    print("\n\n--- SCENARIO 2: Rejection Path ---")
    instance2 = engine.create_instance("adjudication",
                                       initial_data={"applicant_name": "Jane Roe", "property_ref": "PLOT456"})
    engine.run_step(instance2.id)  # Initial automatic steps
    print(engine.get_instance_summary(instance2.id))

    summary_inst2 = engine.get_instance_summary(instance2.id)
    if summary_inst2["status"] == "PAUSED" and summary_inst2["current_node_key"] == "AWAITING_LAO_COORDINATES":
        if "reject_application" in summary_inst2["available_actions"]:
            print("\n>>> User Action: Triggering 'reject_application' at 'AWAITING_LAO_COORDINATES'")
            engine.trigger_action(instance2.id, "reject_application",
                                  {"signature": "LAO_REJ_1", "remarks": "Coordinates invalid."})
            print(engine.get_instance_summary(instance2.id))
        else:
            print("Error: reject_application not available.")
    elif summary_inst2["status"] != "COMPLETED" and summary_inst2["status"] != "FAILED":
        print(f"Error: Instance 2 not in expected state for rejection. Status: {summary_inst2['status']}")

    print("\n--- SCENARIO 2 FINAL STATUS ---")
    print(engine.get_instance_summary(instance2.id))

