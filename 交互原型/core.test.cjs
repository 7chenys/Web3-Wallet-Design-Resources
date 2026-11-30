const {test}=require('node:test');
const assert=require('node:assert/strict');
const C=require('./core.js');
const draft=(patch={})=>({id:'send-1',token:'eth',amount:'0.1',address:C.address(99),mult:1,...patch});
test('金额和助记词格式拒绝错误输入',()=>{
  for(const value of ['','0','-1','NaN','1e3','0.123456789'])assert.throws(()=>C.amount(value));
  assert.equal(C.amount('0.10'),.1);
  assert.equal(C.validateWords(C.WORDS.slice(0,12).join(' ')),12);
  assert.equal(C.validateWords(C.WORDS.join(' ')),24);
  assert.throws(()=>C.validateWords('word-01'));
  assert.throws(()=>C.validateWords([...C.WORDS.slice(1,12),'word-01'].join(' ')));
});
test('最大值保留网络费，发送只扣款一次',()=>{
  const a=C.account(1,'主钱包','Account 1',true);
  assert.equal(C.round(C.total(a)),12846.52);
  assert.equal(C.max(a,'eth'),2.4496);
  assert.throws(()=>C.validateSend(a,draft({amount:'2.45'})),/网络费不足/);
  assert.throws(()=>C.validateSend(a,draft({address:'0x123'})),/地址/);
  assert.throws(()=>C.validateSend(a,draft({address:a.address})),/当前账户/);
  const tx=C.submit(a,draft());
  assert.equal(a.balances.eth,2.3496);
  assert.strictEqual(C.submit(a,draft()),tx);
  C.settle(a,tx);C.settle(a,tx);
  assert.equal(a.balances.eth,2.3496);
});
test('Base 代币要求 Base 网络原生币，观察账户不能签名',()=>{
  const a=C.account(1,'主钱包','Account 1',true);
  assert.throws(()=>C.submit(a,draft({token:'usdc'})),/网络费不足/);
  a.balances['base-eth']=.001;
  C.submit(a,draft({token:'usdc',amount:'100'}));
  assert.equal(a.balances.usdc,3100);
  assert.equal(a.balances['base-eth'],.00099);
  a.type='watch';
  assert.throws(()=>C.validateSend(a,draft()),/观察钱包/);
});
test('兑换输出确认后到账，重复提交和确认不会重复记账',()=>{
  const a=C.account(1,'主钱包','Account 1',true);
  const d={id:'swap-1',from:'eth',to:'usdc-eth',amount:'0.1',slippage:.5};
  const tx=C.swap(a,d);
  assert.equal(a.balances.eth,2.3496);
  assert.equal(a.balances['usdc-eth']||0,0);
  assert.strictEqual(C.swap(a,d),tx);
  C.settle(a,tx);C.settle(a,tx);
  assert.equal(a.balances['usdc-eth'],343.68);
  assert.equal(a.balances.eth,2.3496);
  assert.throws(()=>C.quote('eth','usdc','1'),/Ethereum/);
});
test('失败的输入不改变余额和记录',()=>{
  const a=C.account(1,'主钱包','Account 1',true);
  const before=structuredClone(a);
  assert.throws(()=>C.swap(a,{id:'bad',from:'eth',to:'usdc-eth',amount:'99',slippage:.5}));
  assert.deepEqual(a,before);
  assert.throws(()=>C.submit(a,draft({amount:'99'})));
  assert.deepEqual(a,before);
});
