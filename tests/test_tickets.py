import pytest

from src import tickets


# Start every test with an empty store
@pytest.fixture(autouse=True)
def empty_store():
    tickets.drafts.clear()
    tickets.submitted.clear()


def test_no_approval_means_not_submitted():
    tickets.create_draft("My account is locked")
    assert tickets.submitted == []


def test_only_one_approval():
    ticket = tickets.create_draft("My account is locked")
    tickets.approve(ticket["id"])
    with pytest.raises(tickets.TicketConflict):
        tickets.approve(ticket["id"])
    assert len(tickets.submitted) == 1


def test_cancelled_cannot_be_approved():
    ticket = tickets.create_draft("My account is locked")
    tickets.cancel(ticket["id"])
    with pytest.raises(tickets.TicketConflict):
        tickets.approve(ticket["id"])


def test_unknown_ticket():
    with pytest.raises(tickets.TicketNotFound):
        tickets.approve("99")


def test_device_fault_needs_asset_id():
    ticket = tickets.create_draft("My monitor is broken", is_device_fault=True)
    with pytest.raises(tickets.TicketConflict):
        tickets.approve(ticket["id"])


def test_blank_description():
    with pytest.raises(ValueError):
        tickets.create_draft("   ")
