'''d={'name':'tejesh',
   'roll':32}
print(d)
print(type(d))
      
print(d.get('name'))
print(d.get('roll','name'))
'''
d={'name':['tej','cherry','arjun'],
   'email':['tej@','chey@','arj@']}
'''
#print(d)
f=d.get('name')

#print(f[0])

for i in d:
    print(i)
    

d['mobile']=[898,567,353,450]
print(d)
#d.pop('mobile')
#print(d)


d.clear()
print(d.keys())
print(d.values())
d['name'][1]='dhanu'
print(d)
'''
for value in d.values():
    print(value)
