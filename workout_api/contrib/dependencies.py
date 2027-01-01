from typing import Annotated, Any

from fastapi import Depends

from workout_api.configs.database import get_session

DatabaseDependency = Annotated[Any, Depends(get_session)]
