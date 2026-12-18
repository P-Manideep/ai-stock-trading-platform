import json
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..auth import get_verified_user
from ..database import get_db
from ..models import StockPrediction, User
from ..services.ml_service import predict_stock_price

router = APIRouter()


@router.get("/{symbol}")
def get_prediction(
    symbol: str,
    current_user: User = Depends(get_verified_user),
    db: Session = Depends(get_db),
):
    """Get AI prediction for a stock"""
    clean_symbol = symbol.upper().strip()

    # Check for recent valid prediction (within 1 hour)
    recent = (
        db.query(StockPrediction)
        .filter(
            StockPrediction.symbol == clean_symbol,
            StockPrediction.created_at > datetime.utcnow() - timedelta(hours=1),
            StockPrediction.current_price.isnot(None),
            StockPrediction.current_price > 0,
        )
        .order_by(StockPrediction.created_at.desc())
        .first()
    )

    if recent:
        return {
            "symbol": recent.symbol,
            "current_price": recent.current_price,
            "predicted_price": recent.predicted_price,
            "confidence": recent.confidence,
            "trend": recent.trend,
            "prediction_date": recent.prediction_date,
            "technical_indicators": (
                json.loads(recent.technical_indicators_json)
                if recent.technical_indicators_json
                else None
            ),
            "signal": json.loads(recent.signal_json) if recent.signal_json else None,
        }

    try:
        prediction_data = predict_stock_price(clean_symbol)

        if not prediction_data:
            raise HTTPException(
                status_code=404,
                detail=f"Unable to generate prediction for {clean_symbol}",
            )

        db_prediction = StockPrediction(
            symbol=clean_symbol,
            prediction_date=prediction_data["prediction_date"],
            current_price=prediction_data["current_price"],
            predicted_price=prediction_data["predicted_price"],
            confidence=prediction_data["confidence"],
            trend=prediction_data["trend"],
            technical_indicators_json=json.dumps(prediction_data.get("technical_indicators")),
            signal_json=json.dumps(prediction_data.get("signal")),
        )
        db.add(db_prediction)
        db.commit()

        return prediction_data

    except HTTPException:
        raise
    except Exception as e:
        print(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=f"Error generating prediction: {str(e)}")


@router.get("/")
def get_multiple_predictions(symbols: str, current_user: User = Depends(get_verified_user)):
    """Get predictions for multiple stocks"""
    symbol_list = symbols.split(",")
    predictions = []

    for symbol in symbol_list[:5]:
        try:
            pred = predict_stock_price(symbol.strip())
            if pred:
                predictions.append(pred)
        except Exception:
            continue

    return {"predictions": predictions}