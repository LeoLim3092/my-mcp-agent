# psx.sh class sex tag script : stack-based script
cat pstack.py $4 > px_$3.py; cp px_$3.py p_$3.py; { cat an_${1}_$2.py; } > /dev/null
bash pgo.sh $1 $2 _$3 $3 "$(cat an_${1}_$2.py)
$5"
