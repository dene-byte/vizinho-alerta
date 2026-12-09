
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.db.base import Base


class Contribuicao(Base):
    __tablename__ = "contribuicoes"

    id = Column(Integer, primary_key=True, index=True)

    alerta_id = Column(
        Integer,
        ForeignKey("alertas.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    mensagem = Column(Text, nullable=False)

    status = Column(
        String(20),
        nullable=False,
        default="pendente",
    )

    criado_em = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
