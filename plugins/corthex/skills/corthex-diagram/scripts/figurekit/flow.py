"""The form entry points for flow figures."""
from .flow_chart import flowchart
from .flow_route import request_route
from .flow_stages import project_stages
from .flow_state import state
from .flow_user import user_flow


FORMS = {"flowchart": flowchart, "state": state, "user-flow": user_flow, "route": request_route,
         "stages": project_stages}
