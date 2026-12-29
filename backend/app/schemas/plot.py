from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

CropName = Literal["coconut", "banana", "pepper", "rubber", "arecanut", "rice", "ginger", "turmeric"]


class PlotBase(BaseModel):
    plot_name: str = Field(min_length=1, max_length=100)
    district: str = Field(min_length=1, max_length=50)
    soil_type: str = Field(min_length=1, max_length=50)
    area_cents: float = Field(gt=0)
    crop: CropName


class PlotCreate(PlotBase):
    pass


class PlotUpdate(BaseModel):
    plot_name: str | None = Field(default=None, min_length=1, max_length=100)
    district: str | None = Field(default=None, min_length=1, max_length=50)
    soil_type: str | None = Field(default=None, min_length=1, max_length=50)
    area_cents: float | None = Field(default=None, gt=0)
    crop: CropName | None = None


class PlotOut(PlotBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
