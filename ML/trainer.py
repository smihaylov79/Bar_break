from sklearn.model_selection import RandomizedSearchCV, TimeSeriesSplit
from sklearn.calibration import CalibratedClassifierCV
from xgboost import XGBClassifier
from sklearn.pipeline import Pipeline


def train_xgb(train):
    train = train.drop(columns=["future_ret"])
    X_train = train.drop(columns=["target"])
    y_train = train["target"]

    model = XGBClassifier(
        n_estimators=150,
        max_depth=3,
        learning_rate=0.05,
        subsample=0.6,
        colsample_bytree=0.6,
        gamma=2,
        min_child_weight=10,
        reg_alpha=1.0,
        reg_lambda=2.0,
        objective="binary:logistic",
        eval_metric="logloss",
        use_label_encoder=False,
        tree_method="hist"   # stable and fast
    )

    model.fit(X_train, y_train)
    return model


def train_test_split_time(df, train_ratio=0.8):
    split = int(len(df) * train_ratio)
    train = df.iloc[:split]
    test = df.iloc[split:]
    return train, test


#
# def optimize_xgb(train):
#     X = train.drop(columns=["target"])
#     y = train["target"]
#
#     model = XGBClassifier(
#         objective="binary:logistic",
#         eval_metric="logloss",
#         use_label_encoder=False
#     )
#
#     search = RandomizedSearchCV(
#         estimator=model,
#         param_distributions=param_grid,
#         n_iter=40,
#         scoring="roc_auc",
#         cv=tscv,
#         verbose=1,
#         n_jobs=-1,
#         random_state=42
#     )
#
#     search.fit(X, y)
#     return search.best_estimator_, search.best_params_
