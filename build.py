"""A fixed horizon experiment on a fictional online checkout."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import chisquare, norm
from statsmodels.stats.proportion import proportions_ztest, confint_proportions_2indep
from report import sql, publish, view, row, card

HERE = Path(__file__).resolve().parent


def simulate():
    rng = np.random.default_rng(414)
    n = 14000
    mobile = rng.random(n) < .63
    b = rng.random(n) < .5
    assignments = pd.DataFrame(dict(visitor=np.arange(n), variant=np.where(b,'B','A'),
                                     device=np.where(mobile,'Mobile','Desktop')))
    events = []
    for label, rate in [('order',.22-.07*mobile+b*(.012+.024*mobile)), ('help',.035+.005*mobile+b*.001)]:
        users = np.where(rng.random(n)<rate)[0]
        events.extend((int(i),label,int(rng.integers(0,24))) for i in users)
        events.extend(events[-12:])  # duplicate tracking events
    events.extend((i,'order',36) for i in range(50))
    return assignments, pd.DataFrame(events,columns=['visitor','action','hours'])


def readout(d):
    z = d.groupby('variant')[['visitors','orders','contacts']].sum().loc[['B','A']]
    n, y, h = z.visitors.to_numpy(), z.orders.to_numpy(), z.contacts.to_numpy()
    effect = np.diff((y/n)[::-1])[0]
    _, p = proportions_ztest(y, n)
    low,high = confint_proportions_2indep(y[0],n[0],y[1],n[1],method='newcomb',compare='diff')
    guard_low,guard_high = confint_proportions_2indep(h[0],n[0],h[1],n[1],method='newcomb',compare='diff')
    return z, effect, p, low, high, guard_low, guard_high


def main():
    a,e=simulate()
    assert a.visitor.is_unique and set(e.visitor).issubset(set(a.visitor))
    result=sql(HERE,assignments=a,events=e)
    assert result.visitors.sum()==len(a)
    assert result.orders.sum()==e.query("hours<=24 and action=='order'").visitor.nunique()
    srm=chisquare(a.variant.value_counts()).pvalue
    views, details=[],[]
    for label in ['All visitors','Mobile','Desktop']:
        d=result if label=='All visitors' else result[result.device==label]
        z,lift,p,lo,hi,glo,ghi=readout(d)
        primary=label=='All visitors'
        if primary:
            go = srm>=.01 and p<.05 and lo>0 and ghi<.01
            decision = 'Stage a rollout' if go else 'Hold the rollout'
        details.append(dict(scope=label,lift=lift,p_value=p,lower=lo,upper=hi,help_lower=glo,help_upper=ghi))
        rates=z.orders/z.visitors
        views.append(view(label,'Visitors completing checkout within 24 hours',
            [row('A / Standard',rates.A*100,'%'),row('B / Simplified',rates.B*100,'%')],
            [card('Visitors',f'{z.visitors.sum():,}'),card('Change',f'{lift*100:+.2f} pp'),
             card('95% interval',f'{lo*100:.2f} to {hi*100:.2f} pp'),card('Two sided p',f'{p:.4g}')],
            f"Variant B changed conversion by {lift*100:+.2f} percentage points. The upper confidence limit for extra support contacts is {ghi*100:.2f} points. " +
            ('Compare this with the 1 point safety limit.' if primary else 'This device cut is exploratory. Do not decide rollout from this subgroup.'),
            ['Checkout','Assigned','Converted','Conversion','Contacted help'],
            [[v,int(r.visitors),int(r.orders),f'{r.orders/r.visitors:.2%}',f'{r.contacts/r.visitors:.2%}'] for v,r in z.sort_index().iterrows()],
            'Intervals use the Newcombe method. The primary population is all assigned visitors, not just those who placed an order.'))
    result['conversion']=result.orders/result.visitors
    result['help_rate']=result.contacts/result.visitors
    mde=100*(norm.ppf(.975)+norm.ppf(.80))*np.sqrt(2*.18*.82/7000)
    publish(HERE,views,result,{'inference':pd.DataFrame(details)},decision,
        'Does a shorter checkout increase orders?',
        ('All release checks passed. Start with a limited rollout and monitor support contacts.' if go else 'More visitors bought something, but the test could not rule out too many extra support contacts. Investigate where people need help before expanding.'),
        ['A is the original form. B removes optional checkout fields. One simulated assignment per visitor, 50:50 allocation and a fixed 14,000 visitor sample. All users have a full 24 hour observation window.',
         f'At 18% planning conversion, 7,000 per arm detects about {mde:.2f} points at 80% power by normal approximation. The allocation chi square test gave p = {srm:.3f}.',
         'SQL deduplicates actions within each visitor, excludes late orders and retains nonconverters. A pooled two sided z test assesses conversion. The contact guardrail uses a separate Newcombe interval.',
         'Require positive lift, p below 0.05, an allocation test p of at least 0.01 and an upper 95% limit below +1 percentage point for support. Decide once on all visitors. Device differences are exploratory and effects are simulated.'],
        'variant','device',['conversion','help_rate','visitors','orders'])


if __name__ == '__main__':
    main()
