import data_loader
from mean_forecaster import WeekdayMeanForecaster
from sarima_forecaster import SARIMAForecaster
import pandas as pd
import matplotlib.pyplot as plt


def validate_prediction_and_validation_df(validation_df, predicted_df, start_date, end_date):

    expected_date = pd.date_range(start = start_date, 
                                  end=end_date, 
                                  freq = "D", 
                                  inclusive="left")

    validation_ = [len(validation_df), 
                   validation_df["pickup_date"].nunique(), 
                   validation_df["pickup_date"].min(), 
                   validation_df["pickup_date"].max()]

    predicted_ = [len(predicted_df), 
                   predicted_df["pickup_date"].nunique(), 
                   predicted_df["pickup_date"].min(), 
                   predicted_df["pickup_date"].max()]

    if validation_ != predicted_ :

        raise ValueError("Validation does not match prediction")

    if (len(validation_df["pickup_date"]) != len(expected_date) or 
        len(predicted_df["pickup_date"]) !=len(expected_date)):

        raise ValueError("Length of days does not match")
  
    if ((validation_df["pickup_date"] != expected_date).any() or 
        (predicted_df["pickup_date"] != expected_date).any()):

        raise ValueError("Dates do not match expected dates")

def call_weekday_mean_forecaster():


    baseline = forecaster.compare_forecasting_baseline()
    additional_update_schedules = forecaster.compare_additional_update_schedules()

def compare_weekday_baselines(observation_df, validation_df):

    forecaster = WeekdayMeanForecaster(
        observation_df=observation_df,
        validation_df=validation_df,
        window=None,
        horizon=None
    )

    return forecaster, forecaster.compare_forecasting_baseline()

monthly_dfs = [data_loader.get_data_frame(2024, month) for month in range(1, 13)]

combined_df = pd.concat(monthly_dfs, ignore_index=True).sort_values(by=["pickup_date"])

train_df = combined_df[combined_df["pickup_date"] < "2024-05-01"]
validation_df = combined_df[(combined_df["pickup_date"] >= "2024-05-01") 
                            & (combined_df["pickup_date"] < "2024-06-01")]

test_df = combined_df[(combined_df["pickup_date"] >= "2024-06-01") 
                            & (combined_df["pickup_date"] < "2024-07-01")]



forecaster, weekday_baselines = compare_weekday_baselines(train_df, validation_df)

print(weekday_baselines[weekday_baselines["strategy"] == "fixed"])



order = (2,1,0)
seassional_order = (1,1,0,7)
        
sarima_forecaster = SARIMAForecaster(order, seassional_order)

predicted = sarima_forecaster.fit(train_df).predict(validation_df)


predicted = predicted.reset_index()
predicted.columns = ['pickup_date', 'prediction']


validate_prediction_and_validation_df(validation_df, predicted, "2024-05-01", "2024-06-01")

validation = validation_df[["pickup_date", "pickup_count"]].copy()

sarima_result = pd.merge(validation,
                    predicted,
                    on= "pickup_date",
                    how = "inner")


mae, bias = forecaster.calculate_mae_and_bias(sarima_result["prediction"], sarima_result["pickup_count"])

print(f" MAE: {mae},  BIAS: {bias}")



# # plt.plot(sarima_result["pickup_date"], sarima_result["prediction"], label = "predicted")
# # plt.plot(sarima_result["pickup_date"], sarima_result["pickup_count"], label = "count")

# # plt.legend()
# # plt.show()

# # plt.close("all")

sarima_forecaster.fitted_results.plot_diagnostics()

plt.show()