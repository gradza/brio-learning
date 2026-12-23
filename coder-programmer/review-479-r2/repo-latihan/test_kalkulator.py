from kalkulator import bagi
def test_bagi_nol():
    try:
        bagi(1, 0)
    except ValueError:
        return
    raise AssertionError('harusnya ValueError yang jelas')
if __name__ == '__main__':
    test_bagi_nol(); print('test lulus')
