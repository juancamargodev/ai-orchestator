from graph import workflow
from state import initial_state

final_state = workflow.invoke(initial_state)

print("FINAL STATE:")
print(final_state)