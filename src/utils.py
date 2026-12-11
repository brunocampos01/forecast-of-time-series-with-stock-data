import os
from typing import Dict, Optional, Tuple

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

from statsmodels.tsa.stattools import adfuller

from sklearn.metrics import mean_squared_error
from sklearn.metrics import mean_absolute_percentage_error


def path_to_work(end_directory: str = 'notebooks') -> str:
    """Move the working directory to the repository root when running
    from inside ``end_directory`` (e.g. a notebook), so relative paths
    such as ``data/raw/...`` resolve the same way everywhere."""
    curr_dir = os.getcwd()

    if curr_dir.endswith(end_directory):
        os.chdir('..')
        return f'Changed directory to: {os.getcwd()}'
    return f'Current working directory: {curr_dir}'


def plot_box_plot(df: pd.DataFrame, data_set_name: str,
                  xlim: Optional[Tuple[float, float]] = None) -> None:
    """
    Creates a horizontal seaborn boxplot including all dependent variables.

    Args:
    df: Data to plot
    data_set_name: Name of title for the boxplot
    xlim: Set lower and upper x-limits
    """
    plt.title(f"Horizontal Boxplot {data_set_name}")
    plt.ylabel('Dependent Variables')
    plt.xlabel('Measurement x')
    sns.boxplot(data=df, orient='h', palette='Set2', notch=False)

    # Applied after plotting so seaborn's autoscale does not override it
    if xlim is not None:
        plt.xlim(*xlim)

    plt.show()


def save_image(img, name: str, path: str = 'reports/images/') -> str:
    """Save the figure that owns ``img`` (an Axes or Figure) as PNG."""
    os.makedirs(path, exist_ok=True)
    file_path = os.path.join(path, f"{name}.png")
    fig = img if isinstance(img, plt.Figure) else img.get_figure()
    fig.savefig(file_path)
    print(f"{name} saved at {path}.")
    return file_path


def save_dataframe(df: pd.DataFrame,
                   path: str = 'data/cleansing/df_vale3_cleansing.csv'
                   ) -> None:
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    df.to_csv(path_or_buf=path,
              sep=',',
              index=False,
              encoding='utf8')
    print(f"saved data at {path}")


def test_stationary(timeseries: pd.Series, window: int = 30) -> None:
    """Plot rolling mean/std and run the Augmented Dickey-Fuller test."""
    # Calculate rolling statistics
    rolmean = timeseries.rolling(window=window, center=False).mean()
    rolstd = timeseries.rolling(window=window, center=False).std()

    # Plot rolling statistics
    plt.figure(figsize=(10, 6))
    plt.plot(timeseries, color='blue', label='Original')
    plt.plot(rolmean, color='red', label='Rolling Mean')
    plt.plot(rolstd, color='black', label='Rolling Std')
    plt.legend(loc='best')
    plt.title('Rolling Mean & Standard Deviation')
    plt.show()

    # Perform Dickey-Fuller test
    print('Results of Dickey-Fuller Test:')
    df_test = adfuller(timeseries, autolag=None)
    df_output = pd.Series(
        df_test[0:4],
        index=['Test Statistic',
               'p-value',
               'Lags Used',
               'Number of Observations Used'],
    )
    for k, v in df_test[4].items():
        df_output[f'Critical Value ({k})'] = v

    print(df_output)


# Keep pytest from collecting the helper above as a test
test_stationary.__test__ = False


def show_result_model(
    df_test: pd.Series,
    y_forecast,
    model_name: str,
    dict_results: Dict,
) -> pd.DataFrame:
    """Store MAPE (%) and MSE in ``dict_results`` and plot test vs.
    forecast. ``y_forecast`` must be aligned with ``df_test``."""
    future_forecast = pd.DataFrame(y_forecast,
                                   index=df_test.index,
                                   columns=['previsao'])
    mape = mean_absolute_percentage_error(df_test, future_forecast) * 100
    mse = mean_squared_error(df_test, future_forecast)
    dict_results[model_name] = [mape, mse]

    pd.concat([df_test, future_forecast], axis=1).plot()

    plt.legend()
    plt.grid(True)
    plt.xlabel("Tempo (dias)", fontsize=20)
    plt.ylabel("Preço (R$)", fontsize=20)
    plt.title(f'MAPE = {mape:.2f} % | MSE = {mse:.2f}', fontsize=25)

    return future_forecast
