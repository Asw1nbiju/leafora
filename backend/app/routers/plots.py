from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.plot import Plot
from app.models.user import User
from app.schemas.plot import PlotCreate, PlotOut, PlotUpdate

router = APIRouter(prefix="/plots", tags=["plots"])


def _own_plot(db: Session, plot_id: int, user: User) -> Plot:
    # Filtering by user_id means one farmer can never read or change another's plot.
    plot = db.scalar(select(Plot).where(Plot.id == plot_id, Plot.user_id == user.id))
    if plot is None:
        raise HTTPException(status_code=404, detail="Plot not found")
    return plot


@router.post("", response_model=PlotOut, status_code=status.HTTP_201_CREATED)
def create_plot(data: PlotCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    plot = Plot(user_id=user.id, **data.model_dump())
    db.add(plot)
    db.commit()
    db.refresh(plot)
    return plot


@router.get("", response_model=list[PlotOut])
def list_plots(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return list(db.scalars(select(Plot).where(Plot.user_id == user.id).order_by(Plot.id)))


@router.get("/{plot_id}", response_model=PlotOut)
def get_plot(plot_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _own_plot(db, plot_id, user)


@router.put("/{plot_id}", response_model=PlotOut)
def update_plot(plot_id: int, data: PlotUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    plot = _own_plot(db, plot_id, user)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(plot, field, value)
    db.commit()
    db.refresh(plot)
    return plot


@router.delete("/{plot_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_plot(plot_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    db.delete(_own_plot(db, plot_id, user))
    db.commit()
