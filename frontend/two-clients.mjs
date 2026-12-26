import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
const browser=await chromium.launch({channel:'chrome',headless:true})
const url='http://127.0.0.1:8080'
const title='Live test - reading room'
const comment='Please leave the room unlocked.'
async function login(email,secret){
  const page=await browser.newPage()
  page.setDefaultTimeout(15000)
  page.on('pageerror',e=>console.error(e.message))
  page.on('response',r=>{if(r.status()>=400&&!r.url().endsWith('/me'))console.log(r.status(),new URL(r.url()).pathname)})
  page.on('websocket',s=>s.on('socketerror',e=>console.error('WebSocket',e)))
  await page.goto(url)
  await page.locator('input[type=email]').fill(email)
  await page.locator('input[type=password]').fill(secret)
  await page.getByRole('button',{name:'Sign in',exact:true}).click()
  await page.getByText('Live updates on',{exact:true}).waitFor()
  console.log('Live session established')
  return page
}
try{
  const admin=await login('admin@example.invalid',process.env.CYPRESS_ADMIN_PASSWORD)
  const student=await login('live@example.org',process.env.CYPRESS_STUDENT_PASSWORD)
  async function badge(expected){
    const badge=student.locator('a[href="/notifications"] .badge')
    try{await badge.filter({hasText:new RegExp('^'+expected+'$')}).waitFor()}
    catch(e){console.log('Expected unread',expected,'got',await badge.textContent());throw e}
    console.log('Unread verified',expected)
  }
  await badge(0)
  for(const [key,value] of Object.entries({Title:title,Building:'East',Floor:'1','Room or area':'Library'})){
    await student.getByLabel(key,{exact:true}).fill(value)
  }
  await student.getByLabel('Category').selectOption({label:'Electrical'})
  await student.getByLabel('Description').fill('The fan is noisy.')
  await student.getByRole('button',{name:'Submit report'}).click()
  await student.getByText('No comments yet.').waitFor()
  const studentDoc=await student.evaluate(()=>performance.timeOrigin)
  await admin.getByRole('link',{name:title}).click()
  await admin.getByText('No comments yet.').waitFor()
  await admin.getByRole('button',{name:'Acknowledge report'}).click()
  await student.locator('ol li').filter({hasText:'acknowledged'}).waitFor()
  console.log('Status received')
  await badge(1)
  await student.getByLabel('Public comment').fill('Keep this draft')
  await admin.getByLabel('Public comment').fill(comment)
  await admin.getByRole('button',{name:'Post comment'}).click()
  await student.locator('article').filter({hasText:comment}).waitFor()
  assert.equal(await student.getByLabel('Public comment').inputValue(),'Keep this draft')
  await badge(2)
  console.log('Comment and badge received, draft retained')
  await admin.getByLabel('Internal only',{exact:false}).check()
  await admin.getByLabel('Internal note',{exact:true}).fill('Never show to a student')
  await admin.getByRole('button',{name:'Add internal note'}).click()
  await admin.locator('article').filter({hasText:'Never show to a student'}).waitFor()
  admin.once('dialog',dialog=>dialog.accept())
  await admin.locator('article').filter({hasText:comment}).getByRole('button',{name:'Remove comment'}).click()
  await student.getByText('No comments yet.').waitFor()
  assert.equal(await student.getByText('Never show to a student').count(),0)
  assert.equal(await student.evaluate(()=>performance.timeOrigin),studentDoc)
  await badge(3)
  await student.locator('a[href="/notifications"]').click()
  await student.getByRole('button',{name:'Mark all as read'}).click()
  await badge(0)
  console.log('PASS: live moderation, student privacy and read state')
}finally{await browser.close()}
