import numpy as np
import matplotlib.pyplot as plt
import re

with open("temp.csv","r") as file:
    lines = file.readlines()

header=lines[0].strip().split(",")

html="""
<label for="level">Level:</label>
<select id="level">
<option>all</option>
<option>notice</option>
<option>error</option>
</select>
<label for="event">EventId:</label>
<select id="event">
<option>all</option>
<option>E1</option>
<option>E2</option>
<option>E3</option>
<option>E4</option>
<option>E5</option>
<option>E6</option>
</select>
<button onclick="filtertable()">Filter</button>
<br><br><br><br>
<table>
<thead>
<tr>
"""

for a in header:
    html += f"<th>" + a + "</th>"
html += "</tr></thead><tbody>"
mon={
    "Jan": "01",
    "Feb": "02",
    "Mar": "03",
    "Apr": "04",
    "May": "05",
    "Jun": "06",
    "Jul": "07",
    "Aug": "08",
    "Sep": "09",
    "Oct": "10",
    "Nov": "11",
    "Dec": "12",
}
text=''.join(lines)
eve_date={}
n=len(re.findall(r'notice,',text))
er=len(re.findall(r'error,',text))
count_lines=0
fre=np.zeros((6,))
for i in range(6):
    fre[i]=len(re.findall(fr'E{i+1},',text))
for line in lines[1:]:
    l = line.strip().split(",")
    html += "<tr>"
    m=0
    for field in l:
        html += f"<td>" + field + "</td>"
        if m==1:
            day,month,date,time,year=field.strip().split()
            k = date + "/" + mon[month] + "/" + year + "," + time
            if k not in eve_date:
                eve_date[k]=1
            else:
                eve_date[k]+=1
        m+=1
    html += "</tr>"
html += """
</tbody>
</table>
<script>
function filtertable() {
const l=document.getElementById("level").value;
const e=document.getElementById("event").value;
const t=document.getElementById("table");
const rows=document.getElementsByTagName("tr");

for(let i=1;i<rows.length;++i) {
const a=rows[i].getElementsByTagName("td")[2].textContent;
const b=rows[i].getElementsByTagName("td")[4].textContent;
if(a!==l && l!=="all") rows[i].style.display="none";
if(b!==e && e!=="all") rows[i].style.display="none";
}
}
</script>
</body>
</html>
"""

with open('table.html', 'a') as file:
    file.write(html)



sorted_sec=dict(sorted(eve_date.items(),key = lambda x : (int(x[0].split(",")[0].split("/")[2]),
                                                          int(x[0].split(",")[0].split("/")[1]),
                                                          int(x[0].split(",")[0].split("/")[0]),
                                                          int(x[0].split(",")[1].split(":")[0]),
                                                          int(x[0].split(",")[1].split(":")[1]),
                                                          int(x[0].split(",")[1].split(":")[2]))))

step=len(sorted_sec.keys())//25
plt.plot(sorted_sec.keys(),sorted_sec.values(),marker='o',label="Events vs Time")
plt.legend(loc='upper left')
plt.title("Line-Graph",fontdict={'family': 'serif', 'color': 'blue', 'size': 20},loc="left")
plt.xticks(list(sorted_sec.keys())[::step])
plt.xticks(rotation=45)
plt.tight_layout()
plt.xlabel("Time")
plt.ylabel("Number of Events")
plt.savefig("Line.jpg")
plt.clf()

per=np.array([n/(n+er)*100,er/(n+er)*100])
label = ["Notice","Error"]
plt.pie(per, labels=label, autopct="%1.2f%%")
plt.title("Pie-Graph",fontdict={'family': 'serif', 'color': 'blue', 'size': 20},loc="left")
plt.tight_layout()
plt.savefig("Pie.jpg")
plt.clf()

eve=np.array(["E1","E2","E3","E4","E5","E6"])
plt.bar(eve, fre,  color="r", width=0.5,label="Frequency vs Events")
plt.legend(loc='upper left')
plt.title("Bar-Graph",fontdict={'family': 'serif', 'color': 'blue', 'size': 20},loc="left")
plt.xlabel("Events")
plt.ylabel("Frequency of events")
plt.tight_layout()
plt.savefig("Bar.jpg")
plt.clf()
