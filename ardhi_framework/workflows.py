class WorkflowNode:
    label = None
    previous_node = None
    next_node = None

    def __init__(self, label):
        self.label = label

    def get_tasks(self):
        return []

    def run_tasks(self):
        pass


