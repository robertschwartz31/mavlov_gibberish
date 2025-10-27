with alpha as (

    select 
        x.firstword
        ,x.secondword
        ,x.thirdword
        ,x.fourthword
        ,x.fifthword
        ,sum(1) chunkcount
    from factbiblequintuple x 
    where 1=1
        and x.firstword = @wordvalue
        and x.dimbookkeyone not in @booklist
        and case when x.dimbookkeytwo is not null then x.dimbookkeytwo not in @booklist else true end
    group by 
        x.firstword
        ,x.secondword
        ,x.thirdword
        ,x.fourthword
        ,x.fifthword

)

,beta as (

    select 
        x.firstword
        ,x.secondword
        ,x.thirdword
        ,x.fourthword
        ,x.fifthword
        ,upper(substr(x.firstword, 1, 1)) = substr(x.firstword, 1, 1) as isstartuppercase
        ,x.chunkcount
        ,sum(x.chunkcount) over (order by x.chunkcount desc rows between unbounded preceding and current row) as cumulativecount
        ,sum(sum(x.chunkcount)) over () as total
    from alpha x
    where 1=1
    group by 
        x.firstword
        ,x.secondword
        ,x.thirdword
        ,x.fourthword
        ,x.fifthword
        ,upper(substr(x.firstword, 1, 1)) = substr(x.firstword, 1, 1) 
        ,x.chunkcount
)

select 
    x.firstword
    ,x.secondword
    ,x.thirdword
    ,x.fourthword
    ,x.fifthword
    ,x.isstartuppercase
    ,x.chunkcount
    ,cast(coalesce(lag(cumulativecount) over (order by x.cumulativecount), 1) as integer) - 1 as cumulativecountstart
    ,x.cumulativecount as cumulativecountend
    ,x.total
from beta x
where 1=1