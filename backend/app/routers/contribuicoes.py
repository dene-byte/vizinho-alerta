
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.alerta import Alerta
from app.models.contribuicao import Contribuicao
from app.schemas.contribuicao import (
    ContribuicaoCriar,
    ContribuicaoResposta,
)
from app.core.security import obter_admin_atual


router = APIRouter(tags=["Contribuições"])


# Morador envia uma contribuição para um alerta publicado.
@router.post(
    "/alertas/{alerta_id}/contribuicoes",
    response_model=ContribuicaoResposta,
    status_code=status.HTTP_201_CREATED,
)
def criar_contribuicao(
    alerta_id: int,
    dados: ContribuicaoCriar,
    db: Session = Depends(get_db),
):
    alerta = (
        db.query(Alerta)
        .filter(
            Alerta.id == alerta_id,
            Alerta.status == "publicado",
        )
        .first()
    )

    if alerta is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alerta não encontrado ou não está publicado.",
        )

    nova_contribuicao = Contribuicao(
        alerta_id=alerta_id,
        mensagem=dados.mensagem.strip(),
        status="pendente",
    )

    db.add(nova_contribuicao)
    db.commit()
    db.refresh(nova_contribuicao)

    return nova_contribuicao


# Consulta pública: somente contribuições aprovadas.
@router.get(
    "/alertas/{alerta_id}/contribuicoes",
    response_model=list[ContribuicaoResposta],
)
def listar_contribuicoes_publicadas(
    alerta_id: int,
    db: Session = Depends(get_db),
):
    alerta = (
        db.query(Alerta)
        .filter(
            Alerta.id == alerta_id,
            Alerta.status == "publicado",
        )
        .first()
    )

    if alerta is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alerta não encontrado.",
        )

    return (
        db.query(Contribuicao)
        .filter(
            Contribuicao.alerta_id == alerta_id,
            Contribuicao.status == "aprovada",
        )
        .order_by(Contribuicao.id.desc())
        .all()
    )


# Administrador consulta todas as contribuições.
@router.get(
    "/admin/contribuicoes",
    response_model=list[ContribuicaoResposta],
)
def listar_contribuicoes_admin(
    db: Session = Depends(get_db),
    administrador: str = Depends(obter_admin_atual),
):
    return (
        db.query(Contribuicao)
        .order_by(
            Contribuicao.status.asc(),
            Contribuicao.id.desc(),
        )
        .all()
    )


# Administrador aprova ou rejeita uma contribuição.
@router.patch(
    "/admin/contribuicoes/{contribuicao_id}/status",
    response_model=ContribuicaoResposta,
)
def atualizar_status_contribuicao(
    contribuicao_id: int,
    novo_status: str,
    db: Session = Depends(get_db),
    administrador: str = Depends(obter_admin_atual),
):
    if novo_status not in ["aprovada", "rejeitada"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Status inválido. Utilize aprovada ou rejeitada.",
        )

    contribuicao = (
        db.query(Contribuicao)
        .filter(Contribuicao.id == contribuicao_id)
        .first()
    )

    if contribuicao is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contribuição não encontrada.",
        )

    contribuicao.status = novo_status

    db.commit()
    db.refresh(contribuicao)

    return contribuicao


# Administrador exclui uma contribuição.
@router.delete(
    "/admin/contribuicoes/{contribuicao_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def excluir_contribuicao(
    contribuicao_id: int,
    db: Session = Depends(get_db),
    administrador: str = Depends(obter_admin_atual),
):
    contribuicao = (
        db.query(Contribuicao)
        .filter(Contribuicao.id == contribuicao_id)
        .first()
    )

    if contribuicao is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contribuição não encontrada.",
        )

    db.delete(contribuicao)
    db.commit()

    return None
