from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from database import SessionDep
from inference.base import BaseDetector
from inference.loader import get_detector
from inference.plu_scanner import PLUScanner, get_plu_scanner
from models.fruits import Fruit
from sqlmodel import select

router = APIRouter(prefix='/inference', tags=['inference'])

@router.post('/predictions')
async def create_predictions(
    image: UploadFile = File(...), 
    detector: BaseDetector = Depends(get_detector)
):
    image_bytes = await image.read()
    predictions = await detector.predict(image_bytes)
    return predictions


@router.post('/classify')
async def classify_image(
    image: UploadFile = File(...), 
    detector: BaseDetector = Depends(get_detector),
):
    image_bytes = await image.read()
    predictions = await detector.predict(image_bytes)

    if not predictions.detections:
        return {'message': 'No objects detected'}

    main_prediction = max(predictions.detections, key=lambda det: det.confidence)
    return main_prediction


@router.post('/fruit')
async def detect_fruit(
    session: SessionDep,
    image: UploadFile = File(...), 
    detector: BaseDetector = Depends(get_detector)
):
    image_bytes = await image.read()
    predictions = await detector.predict(image_bytes)

    if not predictions.detections:
        return {'message': 'No objects detected'}
    
    main_prediction = max(predictions.detections, key=lambda det: det.confidence)

    result = await session.execute(
        select(Fruit).where(Fruit.name == main_prediction.label)
    )
    fruit = result.scalar_one_or_none()

    if not fruit:
        raise HTTPException(status_code=404, detail=f'Fruit "{main_prediction.label}" not found')

    return {
        'detection': main_prediction,
        'fruit_info': fruit,
    }


@router.post('/plu')
async def detect_by_plu(
    session: SessionDep,
    image: UploadFile = File(...),
    scanner: PLUScanner = Depends(get_plu_scanner)
):
    image_bytes = await image.read()
    plu_code = scanner.scan(image_bytes)

    if not plu_code:
        raise HTTPException(status_code=404, detail='No PLU barcode found in image')

    result = await session.execute(
        select(Fruit).where(Fruit.plu_code == plu_code)
    )
    fruit = result.scalar_one_or_none()

    if not fruit:
        raise HTTPException(status_code=404, detail=f'Fruit with PLU "{plu_code}" not found')

    return {
        'plu_code': plu_code,
        'fruit_info': fruit,
    }
