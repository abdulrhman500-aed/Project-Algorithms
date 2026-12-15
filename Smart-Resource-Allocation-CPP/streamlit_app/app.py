from __future__ import annotations
import sys, time, random, io
from pathlib import Path
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

APP_DIR = Path(__file__).resolve().parent
ROOT = APP_DIR.parent
sys.path.insert(0, str(APP_DIR))
from backend import cpp

st.set_page_config(page_title="SRA | Smart Resource Allocation", page_icon="◈", layout="wide", initial_sidebar_state="expanded")

# ---------- visual system ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root{--bg:#080d18;--panel:#101827;--panel2:#131f31;--line:rgba(148,163,184,.14);--muted:#91a0b7;--text:#edf3ff;--cyan:#42d6c5;--blue:#6d8cff;--purple:#a78bfa}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:radial-gradient(ellipse at 15% 0%,rgba(40,95,135,.20),transparent 36%),radial-gradient(ellipse at 95% 8%,rgba(94,70,160,.15),transparent 28%),var(--bg);color:var(--text)}
.block-container{padding-top:1.6rem;padding-bottom:3rem;max-width:1500px}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0d1625,#0a111e);border-right:1px solid var(--line)}
[data-testid="stSidebar"] .block-container{padding-top:1.5rem}
.brand{font-family:'Space Grotesk';font-weight:700;font-size:1.22rem;letter-spacing:-.5px;color:#f4f8ff}
.brand span{color:var(--cyan)}
.eyebrow{color:var(--cyan);font-size:.72rem;font-weight:800;letter-spacing:2px;text-transform:uppercase;margin-bottom:.45rem}
.hero{background:linear-gradient(115deg,rgba(23,45,67,.96),rgba(22,31,54,.92) 58%,rgba(49,38,83,.75));border:1px solid rgba(130,175,210,.22);border-radius:22px;padding:28px 32px;position:relative;overflow:hidden;margin-bottom:22px}
.hero:after{content:'◈';position:absolute;right:34px;top:-30px;font-size:180px;color:rgba(66,214,197,.07);font-family:'Space Grotesk'}
.hero h1{font-family:'Space Grotesk';font-size:2.2rem;line-height:1.1;margin:0 0 10px;color:#f4f8ff}
.hero p{color:#aebdd1;margin:0;max-width:720px;font-size:.98rem}
.metric{background:linear-gradient(145deg,rgba(20,33,52,.98),rgba(14,23,38,.98));border:1px solid var(--line);border-radius:17px;padding:17px 19px;min-height:116px}
.metric-label{color:#9cacc2;font-size:.78rem;font-weight:600;margin-bottom:10px}
.metric-value{font-family:'Space Grotesk';font-size:1.8rem;font-weight:700;color:#f3f7ff;letter-spacing:-1px}
.metric-foot{font-size:.72rem;color:#7f91aa;margin-top:5px}
.panel{background:rgba(16,24,39,.86);border:1px solid var(--line);border-radius:17px;padding:19px 21px;margin-bottom:15px}
.panel-title{font-family:'Space Grotesk';font-weight:700;font-size:1.04rem;color:#edf3ff;margin-bottom:4px}
.panel-sub{color:#8fa0b8;font-size:.78rem;margin-bottom:14px}
.section-title{font-family:'Space Grotesk';font-size:1.55rem;font-weight:700;color:#f1f5ff;margin:0}
.section-sub{color:#91a0b7;margin:.3rem 0 1.2rem}
div[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:13px;overflow:hidden}
.stButton>button,.stDownloadButton>button{border-radius:10px;border:1px solid rgba(66,214,197,.32);background:linear-gradient(120deg,#1c8f8a,#256c86);color:white;font-weight:700;min-height:2.55rem}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:#42d6c5;color:white;box-shadow:0 0 0 3px rgba(66,214,197,.10)}
.stTextInput input,.stNumberInput input,.stSelectbox div[data-baseweb="select"],.stFileUploader section{background:#111d2e!important;border-color:var(--line)!important;border-radius:10px!important;color:#eef4ff!important}
.stTabs [data-baseweb="tab-list"]{gap:8px;background:#0e1828;padding:6px;border-radius:12px}
.stTabs [data-baseweb="tab"]{border-radius:9px;color:#a9b7cb}
.stTabs [aria-selected="true"]{background:#1b3548;color:#42d6c5}
div[data-testid="stAlert"]{border-radius:12px}
hr{border-color:var(--line)}
small,.muted{color:#8fa0b8}
</style>
""", unsafe_allow_html=True)

# ---------- data + algorithms ----------
EXPECTED = ["id","price","weight","priority","expected_profit"]
def sample_data():
    p=ROOT/"data"/"products.csv"
    return pd.read_csv(p) if p.exists() else pd.DataFrame([
      [1,120.5,10,3,80],[2,75,5,5,65],[3,230,20,2,150],[4,55,4,4,45],[5,310,25,1,190],
      [6,95,8,5,72],[7,180,15,3,130],[8,40,3,4,30],[9,260,18,2,175],[10,150,12,3,110]],columns=EXPECTED)
def validate(df):
    missing=[c for c in EXPECTED if c not in df.columns]
    if missing: raise ValueError("Missing columns: "+", ".join(missing))
    out=df[EXPECTED].copy()
    for c in EXPECTED: out[c]=pd.to_numeric(out[c],errors="raise")
    if out.isna().any().any(): raise ValueError("Dataset contains missing values.")
    if (out.weight<0).any(): raise ValueError("Weights must be non-negative.")
    return out.reset_index(drop=True)
def py_sort(df,key,algo):
    return df.sort_values(key,ascending=True,kind="mergesort" if algo=="Merge Sort" else "quicksort").reset_index(drop=True)
def sort_data(df,key,algo):
    if cpp.available: return pd.DataFrame(cpp.sort(df.to_dict("records"),key,"merge" if algo=="Merge Sort" else "quick"))
    return py_sort(df,key,algo)
def selection(df,k,key):
    if cpp.available: return cpp.select(df.to_dict("records"),k,key)
    return py_sort(df,key,"Merge Sort").iloc[k-1].to_dict()
def median(df):
    if cpp.available: return cpp.median(df.to_dict("records"))
    return float(df.price.median())
def solve_knapsack(df,cap):
    if cpp.available:
        r=cpp.knapsack(df.to_dict("records"),cap); return r,df.iloc[r["indices"]].copy()
    n=len(df); dp=np.zeros((n+1,cap+1))
    for i in range(1,n+1):
        w=int(df.iloc[i-1].weight); v=float(df.iloc[i-1].expected_profit)
        for c in range(cap+1): dp[i,c]=max(dp[i-1,c],v+dp[i-1,c-w] if w<=c else 0)
    c=cap; idx=[]
    for i in range(n,0,-1):
        if dp[i,c]>dp[i-1,c]: idx.append(i-1); c-=int(df.iloc[i-1].weight)
    idx=idx[::-1]; chosen=df.iloc[idx].copy()
    return {"profit":float(dp[n,cap]),"weight":int(chosen.weight.sum()) if len(chosen) else 0,"indices":idx},chosen

if "products" not in st.session_state: st.session_state.products=sample_data()
if "sort_result" not in st.session_state: st.session_state.sort_result=None
products=st.session_state.products

# ---------- sidebar ----------
with st.sidebar:
    st.markdown('<div class="brand">◈ SRA<span>.</span> <span style="color:#91a0b7;font-size:.68rem;font-weight:500">OPTIMIZER</span></div>',unsafe_allow_html=True)
    st.markdown('<div style="color:#7f91aa;font-size:.72rem;margin:5px 0 22px">SMART RESOURCE ALLOCATION</div>',unsafe_allow_html=True)
    page=st.radio("WORKSPACE",["Overview","Product Inventory","Sorting Studio","Quick Selection","Knapsack Optimizer","Performance Lab","Algorithm Guide"],label_visibility="visible")
    st.markdown("---")
    st.markdown("<div class='eyebrow'>DATA SOURCE</div>",unsafe_allow_html=True)
    up=st.file_uploader("Import product CSV",type=["csv"],label_visibility="collapsed")
    if up is not None:
        try:
            st.session_state.products=validate(pd.read_csv(up)); products=st.session_state.products
            st.success(f"Loaded {len(products):,} products")
        except Exception as e: st.error(str(e))
    if st.button("↺ Restore sample dataset",use_container_width=True):
        st.session_state.products=sample_data(); st.session_state.sort_result=None; st.rerun()
    st.markdown("---")
    st.markdown(f"<div style='font-size:.76rem;color:#91a0b7'>Active dataset<br><b style='color:#eef4ff;font-size:1.1rem'>{len(products):,} products</b></div>",unsafe_allow_html=True)
    st.markdown(f"<div style='font-size:.72rem;color:#71839c;margin-top:16px'>ENGINE · {'C++17 native' if cpp.available else 'Python fallback'}<br>BUILD · Smart Resource Allocation</div>",unsafe_allow_html=True)

# ---------- reusable UI ----------
def header(title,sub,tag="WORKSPACE"):
    st.markdown(f"<div class='eyebrow'>{tag}</div><h2 class='section-title'>{title}</h2><div class='section-sub'>{sub}</div>",unsafe_allow_html=True)
def metric(label,value,foot=""):
    st.markdown(f"<div class='metric'><div class='metric-label'>{label}</div><div class='metric-value'>{value}</div><div class='metric-foot'>{foot}</div></div>",unsafe_allow_html=True)
def panel(title,sub=""):
    st.markdown(f"<div class='panel'><div class='panel-title'>{title}</div><div class='panel-sub'>{sub}</div>",unsafe_allow_html=True)
def money(v): return f"${float(v):,.2f}"
def show_table(df):
    view=df.copy()
    view.columns=[c.replace("_"," ").title() for c in view.columns]
    st.dataframe(view,use_container_width=True,hide_index=True,height=min(440,42+len(view)*36))
def chart_theme(fig,height=320):
    fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font=dict(family="DM Sans",color="#c5d1e2"),height=height,margin=dict(l=10,r=10,t=24,b=10),legend=dict(orientation="h",y=1.12))
    fig.update_xaxes(gridcolor="rgba(148,163,184,.10)",zerolinecolor="rgba(148,163,184,.1)")
    fig.update_yaxes(gridcolor="rgba(148,163,184,.10)",zerolinecolor="rgba(148,163,184,.1)")
    return fig

# ---------- pages ----------
if page=="Overview":
    st.markdown(f"<div class='hero'><div class='eyebrow'>DECISION INTELLIGENCE PLATFORM</div><h1>Allocate smarter.<br>Optimize every resource.</h1><p>Explore product economics, rank opportunities, benchmark algorithm performance, and maximize expected profit under resource constraints.</p></div>",unsafe_allow_html=True)
    total_profit=products.expected_profit.sum(); avg_price=products.price.mean(); med=median(products) if len(products) else 0
    cols=st.columns(4)
    with cols[0]: metric("TOTAL PRODUCTS",f"{len(products):,}","Active inventory")
    with cols[1]: metric("EXPECTED PROFIT",money(total_profit),"Across all products")
    with cols[2]: metric("MEDIAN PRICE",money(med),"QuickSelect-based median")
    with cols[3]: metric("AVERAGE WEIGHT",f"{products.weight.mean():.1f}","Resource units per product")
    st.write("")
    left,right=st.columns([1.45,1])
    with left:
        panel("Profit vs. price","Product opportunity map · bubble size represents resource weight")
        fig=px.scatter(products,x="price",y="expected_profit",size="weight",color="priority",hover_data=["id","weight"],color_continuous_scale="Tealgrn")
        st.plotly_chart(chart_theme(fig,370),use_container_width=True)
        st.markdown("</div>",unsafe_allow_html=True)
    with right:
        panel("Inventory composition","Distribution of expected profit")
        fig=px.histogram(products,x="expected_profit",nbins=12,color_discrete_sequence=["#42d6c5"])
        st.plotly_chart(chart_theme(fig,370),use_container_width=True)
        st.markdown("</div>",unsafe_allow_html=True)
    a,b=st.columns([1,1])
    with a:
        panel("Top profit opportunities","Highest expected profit products")
        show_table(products.nlargest(5,"expected_profit")[EXPECTED]); st.markdown("</div>",unsafe_allow_html=True)
    with b:
        panel("Quick insight","Current dataset health")
        st.markdown(f"<div style='font-size:.9rem;line-height:2;color:#b8c6d8'>• Price range: <b>{money(products.price.min())}</b> – <b>{money(products.price.max())}</b><br>• Highest profit: <b>{money(products.expected_profit.max())}</b><br>• Total resource weight: <b>{products.weight.sum():,}</b><br>• Average priority: <b>{products.priority.mean():.2f} / 5</b></div>",unsafe_allow_html=True)
        st.markdown("</div>",unsafe_allow_html=True)

elif page=="Product Inventory":
    header("Product inventory","Search, inspect, and export the active product dataset.","DATA MANAGEMENT")
    c1,c2,c3=st.columns([1.5,1,1])
    with c1: query=st.text_input("Search by product ID",placeholder="Enter an ID…")
    with c2: sort_col=st.selectbox("Sort by",["id","price","expected_profit","weight","priority"],format_func=lambda x:x.replace("_"," ").title())
    with c3: order=st.selectbox("Order",["Ascending","Descending"])
    filtered=products.copy()
    if query.strip(): filtered=filtered[filtered.id.astype(str).str.contains(query.strip(),case=False)]
    filtered=filtered.sort_values(sort_col,ascending=order=="Ascending")
    st.markdown(f"<div class='panel'><div class='panel-title'>Inventory records</div><div class='panel-sub'>Showing {len(filtered):,} of {len(products):,} products</div>",unsafe_allow_html=True)
    show_table(filtered[EXPECTED]); st.markdown("</div>",unsafe_allow_html=True)
    st.download_button("Download filtered CSV",filtered.to_csv(index=False).encode(),"products_export.csv","text/csv")

elif page=="Sorting Studio":
    header("Sorting studio","Compare Merge Sort and Randomized QuickSort on business metrics.","ALGORITHM WORKBENCH")
    l,r=st.columns([1,1])
    with l:
        key=st.selectbox("Ranking metric",["price","expected_profit"],format_func=lambda x:"Price · ascending" if x=="price" else "Expected profit · ascending")
    with r: algo=st.selectbox("Algorithm",["Merge Sort","Randomized QuickSort"])
    if st.button("▶ Run sorting algorithm",use_container_width=True):
        t=time.perf_counter(); result=sort_data(products,key,algo); elapsed=(time.perf_counter()-t)*1000
        st.session_state.sort_result=(result,elapsed,algo,key)
    if st.session_state.sort_result:
        result,elapsed,used_algo,used_key=st.session_state.sort_result
        x,y,z=st.columns(3)
        with x: metric("EXECUTION TIME",f"{elapsed:.3f} ms",used_algo)
        with y: metric("RECORDS SORTED",f"{len(result):,}","Ascending order")
        with z: metric("SORT KEY",used_key.replace("_"," ").title(),"Business metric")
        st.markdown("<div class='panel'><div class='panel-title'>Sorted output</div><div class='panel-sub'>First 100 rows are displayed</div>",unsafe_allow_html=True)
        show_table(result.head(100)); st.markdown("</div>",unsafe_allow_html=True)
        st.download_button("Export sorted results",result.to_csv(index=False).encode(),"sorted_products.csv","text/csv")
    else: st.info("Choose a metric and algorithm, then run the sort to inspect the ranked inventory.")

elif page=="Quick Selection":
    header("Quick selection","Find ranked products without sorting the entire dataset.","ORDER STATISTICS")
    t1,t2=st.tabs(["K-th product","Median price"])
    with t1:
        c1,c2=st.columns(2)
        with c1: key=st.selectbox("Selection metric",["price","expected_profit"],format_func=lambda x:"K-th cheapest · price" if x=="price" else "K-th most profitable · profit")
        with c2: k=st.number_input("Rank (k)",min_value=1,max_value=max(1,len(products)),value=min(3,max(1,len(products))),step=1)
        if st.button("Find ranked product",use_container_width=True):
            try:
                found=selection(products,int(k),key)
                st.markdown("<div class='panel'><div class='panel-title'>Selection result</div><div class='panel-sub'>QuickSelect · 1-based rank</div>",unsafe_allow_html=True)
                a,b,c=st.columns(3)
                with a: metric("PRODUCT ID",str(found['id']),f"Rank #{k}")
                with b: metric("PRICE",money(found['price']),"Purchase cost")
                with c: metric("EXPECTED PROFIT",money(found['expected_profit']),"Estimated return")
                show_table(pd.DataFrame([found])); st.markdown("</div>",unsafe_allow_html=True)
            except Exception as e: st.error(str(e))
    with t2:
        st.markdown("Find the middle price value; for an even-sized dataset, the two middle values are averaged.")
        if st.button("Calculate median price",use_container_width=True):
            st.markdown(f"<div class='metric'><div class='metric-label'>MEDIAN PRICE</div><div class='metric-value'>{money(median(products))}</div><div class='metric-foot'>QuickSelect-based calculation</div></div>",unsafe_allow_html=True)

elif page=="Knapsack Optimizer":
    header("Knapsack optimizer","Maximize expected profit while respecting a limited resource capacity.","DYNAMIC PROGRAMMING")
    maxw=int(products.weight.sum()) if len(products) else 1
    cap=st.slider("Available capacity (weight units)",min_value=0,max_value=max(1,maxw),value=min(max(1,maxw//2),maxw))
    if st.button("✦ Optimize allocation",use_container_width=True):
        try:
            result,chosen=solve_knapsack(products,cap)
            a,b,c=st.columns(3)
            with a: metric("MAXIMUM PROFIT",money(result['profit']),"Optimal DP solution")
            with b: metric("USED CAPACITY",f"{result['weight']} / {cap}","Weight units")
            with c: metric("SELECTED PRODUCTS",str(len(chosen)),"Reconstructed solution")
            st.markdown("<div class='panel'><div class='panel-title'>Recommended allocation</div><div class='panel-sub'>Products selected by the 0/1 Knapsack dynamic programming algorithm</div>",unsafe_allow_html=True)
            if len(chosen): show_table(chosen[EXPECTED])
            else: st.info("No products fit within this capacity.")
            st.markdown("</div>",unsafe_allow_html=True)
            st.download_button("Export selected allocation",chosen[EXPECTED].to_csv(index=False).encode(),"optimal_allocation.csv","text/csv")
        except Exception as e: st.error(str(e))
    else: st.info("Set a capacity and run the optimizer to generate the maximum-profit product combination.")

elif page=="Performance Lab":
    header("Performance lab","Measure runtime growth across increasing input sizes using the native C++ algorithms when available.","BENCHMARK & ANALYTICS")
    st.markdown("<div class='panel'><div class='panel-title'>Benchmark configuration</div><div class='panel-sub'>Synthetic products are generated with a fixed seed for repeatable input data.</div>",unsafe_allow_html=True)
    sizes=st.multiselect("Input sizes",[100,1000,10000,100000],default=[100,1000,10000])
    repeats=st.slider("Repetitions per test",1,5,3)
    if st.button("Run benchmark suite",use_container_width=True,disabled=not sizes):
        rows=[]; bar=st.progress(0); status=st.empty(); total=len(sizes)*2*repeats; done=0
        rng=np.random.default_rng(42)
        for n in sizes:
            base=pd.DataFrame({"id":np.arange(1,n+1),"price":rng.uniform(10,1000,n),"weight":rng.integers(1,100,n),"priority":rng.integers(1,6,n),"expected_profit":rng.uniform(5,1500,n)})
            for metric_key in ["price","expected_profit"]:
                for method in ["Merge Sort","Randomized QuickSort"]:
                    samples=[]
                    for _ in range(repeats):
                        t=time.perf_counter(); sort_data(base,metric_key,method); samples.append((time.perf_counter()-t)*1000)
                        done+=1; bar.progress(done/total); status.caption(f"Running {method} · {metric_key} · n={n:,} · repetition {len(samples)}/{repeats}")
                    rows.append({"n":n,"metric":metric_key,"algorithm":method,"mean_ms":float(np.mean(samples)),"min_ms":float(np.min(samples)),"max_ms":float(np.max(samples))})
        st.session_state.benchmark=pd.DataFrame(rows); status.success("Benchmark completed.")
    st.markdown("</div>",unsafe_allow_html=True)
    if "benchmark" in st.session_state:
        bdf=st.session_state.benchmark
        fig=px.line(bdf,x="n",y="mean_ms",color="algorithm",symbol="metric",markers=True,log_x=True,log_y=True,color_discrete_sequence=["#42d6c5","#a78bfa"])
        st.plotly_chart(chart_theme(fig,390),use_container_width=True)
        show_table(bdf)
        st.download_button("Download benchmark report",bdf.to_csv(index=False).encode(),"benchmark_results.csv","text/csv")
    else: st.caption("No benchmark results yet. Run the suite to populate the performance report.")

elif page=="Algorithm Guide":
    header("Algorithm guide","A concise reference to the techniques implemented in this project.","ENGINEERING NOTES")
    entries=[("Merge Sort","Divide & Conquer","O(n log n)","O(n log n)","Splits the array into halves, sorts each half recursively, then merges the sorted halves. Stable sorting with predictable worst-case runtime."),("Randomized QuickSort","Divide & Conquer","Expected O(n log n)","O(n²)","Chooses a random pivot to reduce the chance of consistently unbalanced partitions. Worst-case quadratic time remains possible."),("Randomized QuickSelect","Selection","Expected O(n)","O(n²)","Partitions around a random pivot and continues only in the partition containing the target rank. Useful when only one order statistic is required."),("0/1 Knapsack","Dynamic Programming","O(nW)","O(nW)","Builds a DP table over products and capacities, then backtracks through the table to reconstruct the selected product set.")]
    for name,kind,avg,worst,desc in entries:
        st.markdown(f"<div class='panel'><div class='panel-title'>{name} <span style='float:right;color:#42d6c5;font-size:.72rem'>{kind}</span></div><div style='display:flex;gap:30px;margin:12px 0;color:#aab9cd;font-size:.82rem'><span>Typical: <b style='color:#f3f7ff'>{avg}</b></span><span>Worst: <b style='color:#f3f7ff'>{worst}</b></span></div><div style='color:#91a0b7;font-size:.86rem;line-height:1.6'>{desc}</div></div>",unsafe_allow_html=True)
    st.markdown("<div class='panel'><div class='panel-title'>Merge Sort recurrence</div><div style='font-family:monospace;color:#42d6c5;font-size:1.1rem;margin:10px 0'>T(n) = 2T(n/2) + Θ(n)</div><div style='color:#aab9cd'>By the Master Theorem: a = 2, b = 2, f(n) = Θ(n), therefore T(n) = Θ(n log n).</div></div>",unsafe_allow_html=True)

st.markdown("<div style='border-top:1px solid rgba(148,163,184,.13);padding-top:16px;margin-top:30px;color:#6f829d;font-size:.72rem;display:flex;justify-content:space-between'><span>◈ SMART RESOURCE ALLOCATION & OPTIMIZATION</span><span>Algorithm Design & Analysis · C++17 + Streamlit</span></div>",unsafe_allow_html=True)
