import os
import sys

import matplotlib
matplotlib.use('Agg')

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import utils  # noqa: E402


def test_path_to_work_moves_up_from_notebooks(tmp_path, monkeypatch):
    nb_dir = tmp_path / 'notebooks'
    nb_dir.mkdir()
    monkeypatch.chdir(nb_dir)

    msg = utils.path_to_work('notebooks')

    assert os.getcwd() == str(tmp_path)
    assert str(tmp_path) in msg


def test_path_to_work_stays_elsewhere(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    utils.path_to_work('notebooks')

    assert os.getcwd() == str(tmp_path)


def test_save_image_uses_given_path(tmp_path):
    ax = pd.Series([1, 2, 3]).plot()
    out_dir = tmp_path / 'imgs'

    file_path = utils.save_image(ax, 'chart', path=str(out_dir))

    assert os.path.isfile(file_path)
    assert os.path.dirname(file_path) == str(out_dir)


def test_save_dataframe_creates_parent_dir(tmp_path):
    target = tmp_path / 'new' / 'df.csv'
    df = pd.DataFrame({'a': [1, 2]})

    utils.save_dataframe(df, path=str(target))

    pd.testing.assert_frame_equal(pd.read_csv(target), df)


def test_show_result_model_metrics():
    y_true = pd.Series([100.0, 200.0], index=[10, 11], name='preco')
    y_pred = np.array([[110.0], [180.0]])  # 2-D, as Keras returns it
    results = {}

    forecast = utils.show_result_model(y_true, y_pred, 'm', results)

    mape, mse = results['m']
    assert mape == pytest.approx(10.0)
    assert mse == pytest.approx((10 ** 2 + 20 ** 2) / 2)
    assert list(forecast.index) == [10, 11]
