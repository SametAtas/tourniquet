local n=0; math.randomseed(7)
request=function()
  n=n+1; local x=math.random(100)
  if x<=30 then return wrk.format("GET","/page"..math.random(0,39)..".html")
  elseif x<=55 then return wrk.format("GET","/img/p"..math.random(0,59)..".png")
  elseif x<=60 then return wrk.format("GET","/app.js",{["Accept-Encoding"]="gzip"})
  elseif x<=63 then return wrk.format("GET","/old/"..math.random(1,9999)..".html")
  elseif x<=70 then return wrk.format("POST","/api/checkout",{["Content-Type"]="application/x-www-form-urlencoded"},"cart="..math.random(1,9999))
  else return wrk.format("GET","/api/users/"..math.random(1,99999).."?page="..math.random(1,9),{["X-Request-Id"]=string.format("%08x",math.random(0,2^31-1))}) end
end
