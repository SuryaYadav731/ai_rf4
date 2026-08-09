import numpy as np

from visualization.waterfall import Waterfall

wf = Waterfall()

for i in range(200):

    row = np.random.rand(1024)

    wf.update(row)

wf.plot()