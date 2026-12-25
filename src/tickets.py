# Ticket drafts kept on the server (a mock store, not a real ticket system)
from threading import Lock

drafts = {}      # every draft, saved by its ID
submitted = []   # the mock ticket system: only approved tickets go here
lock = Lock()    # stops two requests from approving at the same moment


class TicketNotFound(Exception):
    pass


class TicketConflict(Exception):
    pass


def create_draft(description, asset_id=None, is_device_fault=False):
    description = description.strip()
    if not description:
        raise ValueError("Description cannot be blank")

    with lock:
        ticket_id = str(len(drafts) + 1)
        # The device policy says a faulty device needs an asset ID
        missing = []
        if is_device_fault and not asset_id:
            missing.append("asset_id")

        drafts[ticket_id] = {
            "id": ticket_id,
            "description": description,
            "asset_id": asset_id,
            "missing": missing,
            "status": "draft",
        }
        return drafts[ticket_id]


# Finds a ticket that is still waiting for a decision
def get_open_draft(ticket_id):
    if ticket_id not in drafts:
        raise TicketNotFound("Ticket not found")
    ticket = drafts[ticket_id]
    if ticket["status"] != "draft":
        raise TicketConflict("Ticket is already " + ticket["status"])
    return ticket


def approve(ticket_id):
    with lock:
        ticket = get_open_draft(ticket_id)
        if ticket["missing"]:
            raise TicketConflict("Missing information: " + ", ".join(ticket["missing"]))
        ticket["status"] = "approved"
        submitted.append(ticket)
        return ticket


def cancel(ticket_id):
    with lock:
        ticket = get_open_draft(ticket_id)
        ticket["status"] = "cancelled"
        return ticket
