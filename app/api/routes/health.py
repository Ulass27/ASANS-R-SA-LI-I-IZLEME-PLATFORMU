from fastapi import APIRouter

router = APIRouter(tags=['saglik'])


@router.get('/saglik')
async def saglik() -> dict[str, str]:
    return {'durum': 'calisiyor'}
