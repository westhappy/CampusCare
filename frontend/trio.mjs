import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
const pin=process.env.CAMPUS_PIN
assert.match(pin,/^[A-Za-z0-9+/]{43}=$/)
const browser=await chromium.launch({channel:'chrome',args:['--ignore-certificate-errors-spki-list='+pin]})
const url=process.env.FRESH_DEMO?'https://127.0.0.1:8444':'https://127.0.0.1:8443'
const title='Reading light by the library entrance'
const action=(page,name)=>page.getByRole('button',{name,exact:true}).click()
const see=(page,text)=>page.getByText(text,{exact:true}).first().waitFor()
const start=page=>page.evaluate(()=>performance.timeOrigin)
async function login(role,width){
  const page=await browser.newPage({viewport:{width,height:900}})
  page.setDefaultTimeout(18000)
  page.on('pageerror',error=>console.error(role,error.message))
  await page.goto(url)
  await page.locator('input[type=email]').fill(role==='student'&&!process.env.FRESH_DEMO?'demo@example.org':role+'@example.invalid')
  await page.locator('input[type=password]').fill(process.env['CYPRESS_'+role.toUpperCase()+'_PASSWORD'])
  await action(page,'Sign in')
  await see(page,'Live updates on')
  const link=name=>page.getByRole('link',{name,exact:true})
  await link(role==='student'?'My reports':'Work orders').waitFor()
  assert.equal(await link('Dashboard').count(),role==='student'?0:1)
  for(const name of ['Administration','Student accounts','Service directory']){
    assert.equal(await link(name).count(),role==='admin'?1:0)
  }
  console.log('PASS: signed in, live connection and role navigation',role,width)
  return page
}
async function step(page,n){
  await page.locator('.journey').getByText('Step '+n+' of 6',{exact:true}).waitFor()
  const timeline=page.locator('ol li strong')
  await timeline.nth(n-1).waitFor()
  assert.equal(await timeline.count(),n)
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true)
}
try{
  const admin=await login('admin',1440)
  const tech=await login('staff',768)
  const student=await login('student',360)
  const pages=[admin,tech,student]
  const origins=await Promise.all(pages.map(start))
  for(const [name,value] of Object.entries({Title:title,Building:'Library',Floor:'1','Room or area':'East entrance'})){
    await student.getByLabel(name,{exact:true}).fill(value)
  }
  await student.getByLabel('Category').selectOption({label:'Electrical'})
  await student.getByLabel('Description').fill('The reading light switches off after a minute.')
  await action(student,'Submit report')
  await step(student,1)
  await admin.getByRole('link',{name:title,exact:true}).click()
  await step(admin,1)
  assert.equal(await tech.getByRole('link',{name:title}).count(),0)
  await action(admin,'Acknowledge report')
  await step(student,2)
  await admin.getByLabel('Department').selectOption({label:'Electrical Services'})
  await admin.getByLabel('Technician').selectOption({label:'Demo Staff'})
  await action(admin,'Assign technician')
  await step(student,3)
  await tech.getByRole('link',{name:title,exact:true}).click()
  await step(tech,3)
  assert.equal(new Set(pages.map(p=>p.url())).size,1)
  console.log('DEMO: same report submitted, acknowledged and delivered to assigned technician')
  const note='Store key in locker B'
  const draft='The library is open until six.'
  await student.getByLabel('Public comment').fill(draft)
  await tech.getByLabel('Internal status note (optional)').fill(note)
  await action(tech,'Start repair')
  await step(student,4)
  await step(admin,4)
  await admin.getByText(note,{exact:false}).first().waitFor()
  await tech.getByLabel('Public comment').fill('The fitting has been replaced.')
  await action(tech,'Post comment')
  await see(student,'The fitting has been replaced.')
  assert.equal(await student.getByLabel('Public comment').inputValue(),draft)
  await action(student,'Post comment')
  await see(tech,draft)
  console.log('DEMO: two-way comments and unsent draft preserved')
  await action(tech,'Mark resolved')
  await step(student,5)
  await step(admin,5)
  await see(student,'Your feedback')
  await action(admin,'Close report')
  await Promise.all(pages.map(p=>step(p,6)))
  assert.equal(await student.getByText(note,{exact:false}).count(),0)
  await student.locator('label').filter({hasText:'5 ★'}).click()
  const review='The entrance light is working again.'
  await student.getByLabel('Comment (optional)').fill(review)
  await action(student,'Submit feedback')
  for(const p of pages){
    await see(p,review)
    assert.deepEqual((await p.locator('ol li strong').allTextContents()).map(s=>s.trim().toLowerCase()),
      ['submitted','acknowledged','assigned','in progress','resolved','closed'])
  }
  assert.deepEqual(await Promise.all(pages.map(start)),origins)
  console.log('DEMO: six stages, private status note hidden and rating delivered without reload')
  await student.reload()
  await see(student,review)
  assert.equal(await student.getByRole('button',{name:'Submit feedback'}).count(),0)
  assert.equal(await student.getByText(note,{exact:false}).count(),0)
  console.log('PASS: trio HTTPS and live assignment-to-feedback demonstration, rating persisted')
  const reportUrl=student.url()
  for(const page of pages){
    await action(page,'Sign out')
    await see(page,'CampusCare sign in')
    await page.goto(reportUrl)
    await see(page,'CampusCare sign in')
    await page.getByRole('button',{name:'Sign in',exact:true}).and(page.locator(':enabled')).waitFor()
    assert.equal(await page.getByText(review,{exact:true}).count(),0)
    assert.equal(await page.locator('.journey').count(),0)
    assert.equal(await page.getByText('Live updates on',{exact:true}).count(),0)
  }
  console.log('PASS: all three signed out and reopening the report requires sign-in')
}finally{await browser.close()}
