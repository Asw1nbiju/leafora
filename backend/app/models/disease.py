from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Disease(Base):
    __tablename__ = "diseases"

    id: Mapped[int] = mapped_column(primary_key=True)
    crop_name: Mapped[str] = mapped_column(String(30), index=True)
    disease_name: Mapped[str] = mapped_column(String(100))
    treatment_advice_en: Mapped[str] = mapped_column(Text)
    treatment_advice_ml: Mapped[str] = mapped_column(Text)


class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id: Mapped[int] = mapped_column(primary_key=True)
    plot_id: Mapped[int] = mapped_column(ForeignKey("plots.id"), index=True)
    disease_id: Mapped[int | None] = mapped_column(ForeignKey("diseases.id"), nullable=True)
    image_path: Mapped[str] = mapped_column(String(300))
    confidence: Mapped[float] = mapped_column(Float)
    scanned_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    plot = relationship("Plot", back_populates="diagnoses")
