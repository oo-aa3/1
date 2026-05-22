import pandas as pd

print('商品表:')
df = pd.read_excel('商品表.xlsx')
print(df.head())
print(df.columns.tolist())

print('\n销量表:')
df2 = pd.read_excel('销量表.xlsx')
print(df2.head())
print(df2.columns.tolist())

print('\n用户表:')
df3 = pd.read_excel('用户表.xlsx')
print(df3.head())
print(df3.columns.tolist())

print('\n用户活跃表:')
df4 = pd.read_excel('用户活跃表.xlsx')
print(df4.head())
print(df4.columns.tolist())