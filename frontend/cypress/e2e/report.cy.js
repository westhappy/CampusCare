describe('Student report', () => {
  it('logs in, submits to MySQL, reloads the issue and signs out', () => {
    cy.visit('/')
    cy.get('input[type=email]').type('demo@example.org')
    cy.get('input[type=password]').type(Cypress.env('STUDENT_PASSWORD'), {log:false})
    cy.contains('button','Sign in').click()
    cy.contains('h1','Report an issue')
    const fields = {Title:'AC in 301',Building:'Block A',Floor:'3','Room or area':'301'}
    for (const [label,value] of Object.entries(fields)) {
      cy.contains('label',label).find('input').type(value)
    }
    cy.contains('label','Category').find('select').select('Electrical')
    cy.get('textarea').type('Warm air after ten minutes')
    cy.intercept('POST','/api/v1/issues').as('submit')
    cy.contains('button','Submit report').click()
    cy.wait('@submit').its('response.statusCode').should('eq',201)
    cy.contains('h1','AC in 301')
    cy.reload()
    cy.contains('h1','AC in 301')
    cy.contains('Block A · Floor 3 · 301')
    cy.contains('button','Sign out').click()
    cy.contains('h1','Student sign in')
  })
})
