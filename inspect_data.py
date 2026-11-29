import data_loader
from mean_forecaster import WeekdayMeanForecaster
from sarima_forecaster import SARIMAForecaster
import pandas as pd
import matplotlib.pyplot as plt

def call_weekday_mean_forecaster():


    baseline = forecaster.compare_forecasting_baseline()
    additional_update_schedules = forecaster.compare_additional_update_schedules()

january_df = data_loader.get_data_frame(2024,1)
febuary_df = data_loader.get_data_frame(2024,2)
march_df = data_loader.get_data_frame(2024,3)
april_df = data_loader.get_data_frame(2024,4)

combined_df = pd.concat([january_df, febuary_df, march_df, april_df], ignore_index=True).sort_values(by=["pickup_date"])

train_df = combined_df[combined_df["pickup_date"] < april_df["pickup_date"].min()]

validation_df = combined_df[combined_df["pickup_date"] >= april_df["pickup_date"].min()]

forecaster = WeekdayMeanForecaster(
    observation_df=combined_df,
    validation_df=validation_df,
    window=14,
    horizon=14
)


sarima_forecaster = SARIMAForecaster((1,0,0), (1,1,0,7))

predicted = sarima_forecaster.fit(train_df).predict(validation_df)


predicted = predicted.reset_index()
predicted.columns = ['pickup_date', 'prediction']
validation = validation_df[["pickup_date", "pickup_count"]].copy()

sarima_result = pd.merge(validation,
                       predicted,
                       on= "pickup_date",
                       how = "inner")


mae, bias = forecaster.calculate_mae_and_bias(sarima_result["prediction"], sarima_result["pickup_count"])

print(f" MAE: {mae},  BIAS: {bias}")

plt.plot(sarima_result["pickup_date"], sarima_result["prediction"], label = "predicted")
plt.plot(sarima_result["pickup_date"], sarima_result["pickup_count"], label = "count")

plt.legend()
plt.show()

plt.close("all")

sarima_forecaster.fitted_results.plot_diagnostics()

plt.show()