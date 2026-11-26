import numpy as np
import pandas as pd
from .config import FEATURES
from .training import train_and_save

class Predictor:
    def __init__(self):
        bundle, self.metrics = train_and_save()
        self.model, self.anomaly, self.version = bundle["model"], bundle["anomaly"], bundle["version"]

    def frame(self, features):
        clean = {}
        for name in FEATURES:
            value = float(features.get(name, 0))
            clean[name] = min(max(value, 0.0), 1e9)
        return pd.DataFrame([clean], columns=FEATURES)

    def predict(self, features):
        frame = self.frame(features)
        probabilities = self.model.predict_proba(frame)[0]
        idx = int(np.argmax(probabilities))
        label = str(self.model.classes_[idx])
        return {"label":label,"confidence":float(probabilities[idx]),"is_threat":label != "Normal",
                "anomaly":bool(self.anomaly.predict(frame)[0] == -1),"probabilities":dict(zip(self.model.classes_,map(float,probabilities))),"model_version":self.version}

    def explain(self, features, top_n=8):
        frame = self.frame(features); prediction = self.predict(features)
        try:
            import shap
            values = shap.TreeExplainer(self.model).shap_values(frame)
            class_index = list(self.model.classes_).index(prediction["label"])
            if isinstance(values, list): impacts = values[class_index][0]
            elif getattr(values,"ndim",0) == 3: impacts = values[0,:,class_index]
            else: impacts = values[0]
            method = "SHAP TreeExplainer"
        except Exception as exc:
            raise RuntimeError(f"SHAP explanation failed: {exc}") from exc
        items = [{"feature":f,"value":float(frame.iloc[0][f]),"contribution":float(v),"direction":"increases" if v>=0 else "decreases"} for f,v in zip(FEATURES,impacts)]
        items.sort(key=lambda x:abs(x["contribution"]),reverse=True)
        top=items[:top_n]; lead=top[0]
        return {**prediction,"method":method,"top_features":top,"explanation":f"The model classified this flow as {prediction['label']} ({prediction['confidence']:.1%} confidence). The strongest measured contribution came from {lead['feature']}, which {lead['direction']} support for this prediction."}

predictor = Predictor()
