#!/bin/bash

echo "LineId,Month,Date,Time,Level,Component,PID,Content,EventId,EventTemplate" > c.csv

tr -d '\r' < "$1" > a.csv

sed -E 's/(([A-Za-z]+)[ ]+([0-9]+)[ ]+([0-9:]+)[ ]*([A-Za-z]*)[ ]+([.A-Za-z_\(\) -]+)\[*([0-9.]*)\]*: )/\2,\3,\4,\5,\6,\7,/g' a.csv | awk -v f="$2" -v t="$3" '
BEGIN {
    c=1;
    FS=","
    OFS=",";
    is_valid=1;
    mon["Jan"]=1;
    mon["Feb"]=2;
    mon["Mar"]=3;
    mon["Apr"]=4;
    mon["May"]=5;
    mon["Jun"]=6;
    mon["Jul"]=7;
    mon["Aug"]=8;
    mon["Sep"]=9;
    mon["Oct"]=10;
    mon["Nov"]=11;
    mon["Dec"]=12;
    split(f,from," ")
    split(t,to," ")
    split(from[3],f_time,":")
    split(to[3],t_time,":")
    from[1]=mon[from[1]]
    to[1]=mon[to[1]]
}
{
    filter=1
    split($3,time,":")
    a=mon[$1]
    if(NF>=6) {
        if(a < fromp[1] || a > to[1]) {
            filter=0;
        }
        else {
            if(a==from[1]) {
                if($2<from[2]) {
                    filter=0;
                }
                else if($2==from[2]) {
                    for(i=1;i<4;++i) {
                        if(time[i]!=f_time[i]) {
                            if(time[i]<f_time[i]) filter=0;
                            break;
                        }
                    }
                }
            }
            if(a==to[1]) {
                if($2>to[2]) {
                    filter=0;
                }
                else if($2==to[2]) {
                    for(i=1;i<4;++i) {
                        if(time[i]!=t_time[i]) {
                            if(time[i]>t_time[i]) filter=0;
                            break;
                        }
                    }
                }
            }
        }
        if(filter) {
            print c,$0;
            (( c+=1 ));
        }
    }
    else {
        is_valid=0;
    }
}
END {
    if(!is_valid) {
        print "It is not a valid file";
    }
}
' > b.csv

tail -n +2 Linux_templates.csv | while read -r line; do
    template=$(echo "$line" | cut -d "," --complement -f 1)
    event=$(echo "$line" | cut -d "," -f 1)
    t=$(echo "$template" | sed 's/\[/\\[/g')
    t=$(echo "$t" | sed 's/\]/\\]/g')
    t=$(echo "$t" | sed 's/\*/\\*/g')
    t=$(echo "$t" | sed 's/\./\\\./g')
    if [[ "$event" == "E16" ]]; then
        t=$(echo "$t" | sed 's/<\\\*>/\[^ \]\* $/g')
    elif [[ "$event" == "E79" ]]; then
        t="PCI: Probing PCI hardware$"
    else 
        t=$(echo "$t" | sed 's/<\\\*>/\.\*/g')
    fi

    t=$(echo "$t" | cut -d '"' -f 2)
    echo "$t"
    grep "$t" b.csv | while read -r line; do
        if echo "$template" | grep -q ',' ; then
            a=$(echo "$line" | cut -d "," -f 1-7)
            b=$(echo "$line" | cut -d "," --complement -f 1-7 | sed 's/"/""/g' )
            echo "${a},\"${b}\",${event},${template}" >> c.csv
        else
            echo "${line},${event},${template}" >> c.csv
        fi
    done
done

sort -n -t "," -k 1 c.csv > temp.csv

tail -n 1 b.csv

rm -f a.csv b.csv c.csv