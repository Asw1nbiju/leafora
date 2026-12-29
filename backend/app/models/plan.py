from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class CropTemplate(Base):
    __tablename__ = "crop_templates"

    id: Mapped[int] = mapped_column(primary_key=True)
    crop_name: Mapped[str] = mapped_column(String(30), unique=True)
    plan_type: Mapped[str] = mapped_column(String(20))  # "perennial" or "seasonal"
    version: Mapped[str] = mapped_column(String(20), default="1.0")

    tasks = relationship("TemplateTask", back_populates="template", cascade="all, delete-orphan")


class TemplateTask(Base):
    __tablename__ = "template_tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    template_id: Mapped[int] = mapped_column(ForeignKey("crop_templates.id"), index=True)
    task_type: Mapped[str] = mapped_column(String(30))
    day_offset: Mapped[int] = mapped_column(Integer)  # days from planting date
    repeat_days: Mapped[int] = mapped_column(Integer, default=0)  # 0 = no repeat
    growth_stage: Mapped[str | None] = mapped_column(String(30), nullable=True)

    template = relationship("CropTemplate", back_populates="tasks")


class Plan(Base):
    __tablename__ = "plans"

    id: Mapped[int] = mapped_column(primary_key=True)
    plot_id: Mapped[int] = mapped_column(ForeignKey("plots.id"), index=True)
    template_id: Mapped[int] = mapped_column(ForeignKey("crop_templates.id"))
    planting_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), default="active")

    plot = relationship("Plot", back_populates="plans")
    tasks = relationship("Task", back_populates="plan", cascade="all, delete-orphan")


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    plan_id: Mapped[int] = mapped_column(ForeignKey("plans.id"), index=True)
    diagnosis_id: Mapped[int | None] = mapped_column(ForeignKey("diagnoses.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(200))
    task_type: Mapped[str] = mapped_column(String(30))
    due_date: Mapped[date] = mapped_column(Date, index=True)
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending / done

    plan = relationship("Plan", back_populates="tasks")
