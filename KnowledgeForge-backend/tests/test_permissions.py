from uuid import uuid4

from app.api.deps import membership_for
from app.models import Membership, Role, User


def test_membership_for_matches_organization():
    organization_id = uuid4()
    user = User(email="owner@example.com")
    user.memberships = [Membership(organization_id=organization_id, user_id=uuid4(), role=Role.owner)]

    membership = membership_for(user, organization_id)

    assert membership is not None
    assert membership.role == Role.owner
    assert membership_for(user, uuid4()) is None
