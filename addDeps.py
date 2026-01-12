import pandas as pd


df = pd.read_csv(r'./data/traitsV2.csv')

for key, value in df.dependencies.iteritems():
    isNull = pd.isnull(value)
    if not isNull:
        vals = value.split(',')
        print(key, vals)
        for dep in vals:
            cat = dep.split(':')[0]
            d = dep.split(':')[1]
            col = f'{cat}Dependencies'

            multi = not pd.isnull(df.loc[key, col])

            if multi:
                d = f"{df.loc[key, col]},{d}"

            df.loc[key, col] = d

for key, value in df.incompatibilities.iteritems():
    isNull = pd.isnull(value)
    if not isNull:
        vals = value.split(',')
        print(key, vals)
        for dep in vals:
            cat = dep.split(':')[0]
            d = dep.split(':')[1]
            col = f'{cat}Incompatibilities'

            multi = not pd.isnull(df.loc[key, col])

            if multi:
                d = f"{df.loc[key, col]},{d}"

            df.loc[key, col] = d

df.to_csv('./data/traitsV4.csv')