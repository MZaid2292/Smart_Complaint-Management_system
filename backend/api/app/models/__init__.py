"""SQLAlchemy models mapped onto the EXISTING Supabase tables.

Columns and types mirror supabase/schema_inspection.json exactly. Server-side
defaults (gen_random_uuid(), now(), status defaults, triggers) belong to the
database, so they are declared as FetchedValue and never emitted by the API.
"""

from app.models.complaint import Complaint
from app.models.contractor import Contractor
from app.models.job import Contract, Job
from app.models.municipality import Municipality
from app.models.profile import Profile

__all__ = ["Complaint", "Contract", "Contractor", "Job", "Municipality", "Profile"]
