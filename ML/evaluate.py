# def evaluate_xgb(model, test):
#     X_test = test.drop(columns=["target"])
#     y_test = test["target"]
#
#     preds = model.predict_proba(X_test)[:,1]
#     test = test.copy()
#     test["pred"] = preds
#
#     # Simple accuracy
#     accuracy = ((preds > 0.5) == y_test).mean()
#
#     return accuracy, test


def evaluate_xgb(model, test_df):
    test_df = test_df.drop(columns=["future_ret"])
    X_test = test_df.drop(columns=["target"])
    y_test = test_df["target"]

    preds = model.predict_proba(X_test)[:, 1]

    test_df = test_df.copy()
    test_df["pred"] = preds

    accuracy = ((preds > 0.5) == y_test).mean()
    return accuracy, test_df
