#!/bin/bash

echo "LineId,Date,Time,Pid,Tid,Level,Component,Content,EventId,EventTemplate" > c.csv

tr -d '\r' < "$1" > a.csv

sed 's/\(\([0-1][0-9]-[0-3][0-9]\)[ ]\+\([.0-9:]\+\)[ ]\+\([0-9]\+\)[ ]\+\([0-9]\+\)[ ]\+\([A-Z]\)[ ]\+\([A-Za-z]\+\)[: ]\+\)/\2,\3,\4,\5,\6,\7,/g' a.csv | awk -v f="$2" -v t="$3" '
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
    split(f,from," ");
    split(t,to," ");
    split(from[3],f_time,":");
    split(to[3],t_time,":");
    from[1]=mon[from[1]];
    to[1]=mon[to[1]];
    f_time[4] = from[4];
    t_time[4] = to[4];
}
{
    filter=1;
    split($1,date,"-");
    split($2,time,":");
    split(time[3],micro_sec,".");
    time[3]=micro_sec[1];
    time[4]=micro_sec[2];
    if($1 ~ /[0-1][0-9]-[0-3][0-9]/ && $2 ~ /[.0-9:]+/ && $3 ~ /[0-9]+/ && $4 ~ /[0-9]+/ && $5 ~ /[A-Z]/ && $6 ~ /[A-Za-z]+/) {
        if(date[1] < from[1] || date[1] > to[1]) {
            filter=0;
        }
        else {
            if(date[1]==from[1]) {
                if(date[2]<from[2]) {
                    filter=0;
                }
                else if(date[2]==from[2]) {
                    for(i=1;i<5;++i) {
                        if(time[i]!=f_time[i]) {
                            if(time[i]<f_time[i]) filter=0;
                            break;
                        }
                    }
                }
            }
            if(date[1]==to[1]) {
                if(date[2]>to[2]) {
                    filter=0;
                }
                else if(date[2]==to[2]) {
                    for(i=1;i<5;++i) {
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

tail -n +2 Android_templates.csv | while read -r line; do
    template=$(echo "$line" | cut -d "," --complement -f 1)
    event=$(echo "$line" | cut -d "," -f 1)
    t=$(echo "$template" | sed 's/\[/\\[/g')
    t=$(echo "$t" | sed 's/\]/\\]/g')
    t=$(echo "$t" | sed 's/\*/\\*/g')
    if [[ "$event" == "E41" || "$event" == "E131" ]]; then
        t=$(echo "$t" | sed 's/<\\\*>/\.\*/g')
    elif [[ "$event" == "E165" ]]; then
        t=$(echo "$t" | sed 's/<\\\*>/\[^ \]\*$/g')
    else 
        t=$(echo "$t" | sed 's/<\\\*>/\[^ \]\*/g')
    fi
    t=$(echo "$t" | cut -d '"' -f 2)
    # echo $t
    # echo "$t,$event"
    # sed -n "s/\($t\)\b/$line,$event,$template/gp" b.csv >> c.csv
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
