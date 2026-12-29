from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Plot(Base):
    __tablename__ = "plots"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    plot_name: Mapped[str] = mapped_column(String(100))
    district: Mapped[str] = mapped_column(String(50))
    soil_type: Mapped[str] = mapped_column(String(50))
    area_cents: Mapped[float] = mapped_column(Float)
    crop: Mapped[str] = mapped_column(String(30))

    owner = relationship("User", back_populates="plots")
    plans = relationship("Plan", back_populates="plot", cascade="all, delete-orphan")
    diagnoses = relationship("Diagnosis", back_populates="plot", cascade="all, delete-orphan")
