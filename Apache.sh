#!/bin/bash
echo "LineId,Time,Level,Content,EventId,EventTemplate" > "temp.csv"

tr -d '\r' < "$1" > a.csv

sed -e 's/\(\[\([A-Za-z0-9 :]\+\)\] \[\([A-Za-z]\+\)\] \)/\2,\3,/g' a.csv \
    -e's/\(jk2_init() Found child [0-9]\+ in scoreboard slot [0-9]\+\)/\1,E1,jk2_init() Found child <*> in scoreboard slot <*>/g' \
    -e 's/\(workerEnv.init() ok \/[.-_A-Za-z]\+\)/\1,E2,workerEnv.init() ok <*>/g' \
    -e's/\(mod_jk child workerEnv in error state [0-9]\+\)/\1,E3,mod_jk child workerEnv in error state <*>/g' \
    -e 's/\(\[client [.0-9]\+\] Directory index forbidden by rule: \/[.-_A-Za-z]\+\)/\1,E4,[client <*>] Directory index forbidden by rule: <*>/g' \
    -e "s/\(jk2_init() Can't find child [0-9]\+ in scoreboard\)/\1,E5,jk2_init() Can't find child <*> in scoreboard/g" \
    -e's/\(mod_jk child init [0-9]\+\)/\1,E6,mod_jk child init <*> <*>/g' | awk -v f="$2" -v t="$3" '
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
    split(f, from, " ");
    split(t, to, " ");
    split(from[3], f_time, ":");
    split(to[3], t_time, ":");
    from[1]=mon[from[1]]
    to[1]=mon[to[1]]
}
{
    filter=1;
    split($1, now, " ");
    split(now[4], n_time, ":");
    now[2]=mon[now[2]]

    if(now[5] < from[4] || now[5] > to[4]) {
        filter=0;
    }
    else {
        if(now[5]==from[4]) {
            for(i=1; i<4; ++i) {
                if(i==3) {
                    for(j=1; j<4; ++j) {
                        if(n_time[j] != f_time[j]) {
                            if(n_time[j] < f_time[j]) filter=0;
                            break;
                        }
                    }
                }
                if(now[i+1] != from[i]) {
                    if(now[i+1] < from[i]) filter=0;
                    break;
                }
            }
        }
        if(now[5]==to[4]) {
            for(i=1; i<4; ++i) {
                if(i==3) {
                    for(j=1; j<4; ++j) {
                        if(n_time[j] != t_time[j]) {
                            if(n_time[j] > t_time[j]) filter=0;
                            break;
                        }
                    }
                }
                if(now[i+1] != to[i]) {
                    if(now[i+1] > to[i]) filter=0;
                    break;
                }
            }
        }

    }

    if(filter) {
        if($1 ~ /[A-Za-z0-9 :]+/) {
            if($2 == "notice" || $2 == "error" ) {
                print c,$0;
                c+=1;
            }
            else {
                is_valid=0;
            }
        }
        else {
            is_valid=0;
        }
    }
}
END {
    if(!is_valid) {
        print "It is not a valid file";
    }
}
' >> temp.csv  
tail -n -1 temp.csv

rm -f a.csv
