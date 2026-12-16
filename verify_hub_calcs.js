const assert=require('node:assert/strict');const {mortgage:m,shopee:s,nhi:n}=require('./assets/hub-calcs');
assert.equal(m(1200,0,1,0).base,100);assert.equal(m(2400,0,2,1).after,200);assert.equal(m(10000,2,30,0).extra,0);assert.throws(()=>m(1,2,3,3));
for(const a of [0,999,1000,1001]){const r=s(a,0,0,0);assert.equal(r.fixed,65);assert.equal(r.percent,a*.065);assert.equal(r.netFixed,a-65);}
assert.equal(n(19999).fee,0);assert.equal(n(20000).fee,422);assert.equal(n(12000000).fee,211000);assert.equal(n(20000,'salary').fee,0);assert.equal(n(45000,'salary').fee,950);assert.equal(n(29499,'salary').fee,0);assert.equal(n(29500,'salary').fee,622);
console.log('PASS: mortgage 4, Shopee 4, NHI 7 cases; NHI official 45000 => 950');
