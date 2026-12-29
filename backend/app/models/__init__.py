# Import every model so SQLAlchemy registers all tables on Base.metadata.
from app.models.disease import Diagnosis, Disease  # noqa: F401
from app.models.plan import CropTemplate, Plan, Task, TemplateTask  # noqa: F401
from app.models.plot import Plot  # noqa: F401
from app.models.user import User  # noqa: F401
