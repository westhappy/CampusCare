import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
const pin=process.env.CAMPUS_PIN
assert.match(pin,/^[A-Za-z0-9+/]{43}=$/)
const browser=await chromium.launch({channel:'chrome',args:['--ignore-certificate-errors-spki-list='+pin]})
try{
  const page=await browser.newPage()
  page.setDefaultTimeout(15000)
  let encrypted=false
  page.on('websocket',ws=>{if(ws.url().startsWith('wss://127.0.0.1:8443/socket.io/'))encrypted=true})
  await page.goto('https://127.0.0.1:8443')
  await page.locator('input[type=email]').fill('demo@example.org')
  await page.locator('input[type=password]').fill(process.env.CYPRESS_STUDENT_PASSWORD)
  await page.getByRole('button',{name:'Sign in',exact:true}).click()
  await page.getByText('Live updates on',{exact:true}).waitFor()
  assert.ok(encrypted)
  const cookies=await page.context().cookies()
  assert.ok(cookies.some(c=>c.name.endsWith('_session')&&c.secure&&c.httpOnly&&c.sameSite==='Lax'))
  assert.ok(cookies.some(c=>c.name==='XSRF-TOKEN'&&c.secure))
  await page.getByRole('button',{name:'Sign out'}).click()
  await page.locator('input[type=email]').waitFor()
  console.log('PASS: staging HTTPS login, secure cookies, WSS and logout')
}finally{await browser.close()}
