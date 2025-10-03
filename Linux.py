import numpy as np
import csv
import matplotlib.pyplot as plt

html="""
<table>
    <thead>
        <tr>
"""
with open("temp.csv","r",newline='') as file:
    reader=csv.reader(file)
    header=next(reader)
    for i in header:
        html += f"<th>" + i + "</th>"
    html+="</tr></thead><tbody><tr>"
    component={}
    level={}
    traffic={}
    count_lines=0

    mon={
    "Jan": 1,
    "Feb": 2,
    "Mar": 3,
    "Apr": 4,
    "May": 5,
    "Jun": 6,
    "Jul": 7,
    "Aug": 8,
    "Sep": 9,
    "Oct": 10,
    "Nov": 11,
    "Dec": 12,
    }

    for i in reader:
        count_lines+=1
        date_time=i[1] + " " + i[2] + "," + i[3]

        if date_time not in traffic.keys():
            traffic[date_time]=1
        else:
            traffic[date_time]+=1

        if i[5] not in component.keys():
            component[i[5]]=1
        else:
            component[i[5]]+=1

        if i[4] not in level.keys():
            level[i[4]]=1
        else:
            level[i[4]]+=1
        
        for f in i:
            html+=f"<td>" + f + "</td>"
        html+="</tr>"
    html+="</tbody></table></body></html>"
with open('table.html', 'a') as file:
    file.write(html)

sorted_traffic=dict(sorted(traffic.items(),key=lambda x : (mon[x[0].split(" ")[0]],
                                                          int(x[0].split(" ")[1].split(",")[0]),
                                                          int(x[0].split(",")[1].split(":")[0]),
                                                          int(x[0].split(",")[1].split(":")[1]),
                                                          int(x[0].split(",")[1].split(":")[2]))))

step_size=len(sorted_traffic.keys())//25
plt.plot(sorted_traffic.keys(),sorted_traffic.values(),marker='o',label="Events vs Time")
plt.legend(loc='upper left')
plt.title("Line-Graph",fontdict={'family': 'serif', 'color': 'blue', 'size': 20},loc="left")
plt.xticks(list(sorted_traffic.keys())[::step_size])
plt.xticks(rotation=45)
plt.tight_layout()
plt.xlabel("Time")
plt.ylabel("Number of Events")
plt.savefig("Line.jpg")
plt.clf()


per=np.array(list(level.values()))
per=per/count_lines*100
label = np.array(list(level.keys()))
plt.pie(per, labels=label, autopct="%1.2f%%")
plt.title("Pie-Graph",fontdict={'family': 'serif', 'color': 'blue', 'size': 20},loc="left")
plt.tight_layout()
plt.savefig("Pie.jpg")
plt.clf()

eve=np.array(list(component.keys()))
fre=np.array(list(component.values()))
plt.bar(eve, fre,  color="r", width=0.5,label="Frequency vs Components")
plt.legend(loc='upper left')
plt.title("Bar-Graph",fontdict={'family': 'serif', 'color': 'blue', 'size': 20},loc="left")
plt.xlabel("Events")
plt.xticks(rotation=45)
plt.ylabel("Frequency of event components")
plt.tight_layout()
plt.savefig("Bar.jpg")
plt.clf()