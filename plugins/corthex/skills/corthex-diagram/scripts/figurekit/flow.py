"""The form entry points for flow figures."""
from .flow_chart import flowchart
from .flow_state import state


FORMS = {"flowchart": flowchart, "state": state}
