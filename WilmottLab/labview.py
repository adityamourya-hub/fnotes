"""Consistent static figures in Jupyter and exported notebooks."""
from io import BytesIO
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cycler import cycler
from IPython.display import Image, display
import pandas as pd

colors = ['#007971','#CB562E','#33568E','#896493','#AE8112','#428BAD']
plt.rcParams.update({
    'font.size':10,'axes.titleweight':'bold','axes.titlelocation':'left',
    'axes.titlepad':13,'axes.grid':True,'grid.color':'#E2E8EB',
    'axes.spines.top':False,'axes.spines.right':False,
    'axes.spines.left':False,'axes.edgecolor':'#D4DDE0',
    'axes.prop_cycle':cycler(color=colors),'axes.axisbelow':True,
    'text.color':'#17334A','axes.labelcolor':'#334B5C',
    'ytick.color':'#435865','xtick.color':'#435865','lines.linewidth':1.8})
pd.set_option('display.precision',5)

def show(fig):
    buf = BytesIO()
    fig.savefig(buf,dpi=125,bbox_inches='tight',facecolor='white',pad_inches=.22)
    plt.close(fig)
    display(Image(data=buf.getvalue(),format='png',width=850))

def chart(data, title, ylabel, xlabel='', kind='line'):
    fig, ax = plt.subplots(figsize=(8.5,3.2))
    data.plot(ax=ax,kind=kind,rot=0,legend=isinstance(data,pd.DataFrame))
    ax.set(title=title,ylabel=ylabel,xlabel=xlabel)
    if ax.get_legend():
        ax.legend(frameon=False,fontsize=9,ncol=2)
    show(fig)

