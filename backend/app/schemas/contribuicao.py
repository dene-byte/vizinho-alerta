
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ContribuicaoCriar(BaseModel):
    mensagem: str = Field(
        min_length=5,
        max_length=1000,
    )


class ContribuicaoResposta(BaseModel):
    id: int
    alerta_id: int
    mensagem: str
    status: str
    criado_em: datetime

    model_config = ConfigDict(from_attributes=True)
