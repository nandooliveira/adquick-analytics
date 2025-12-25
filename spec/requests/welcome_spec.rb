require 'rails_helper'

RSpec.describe "Welcome", type: :request do
  describe "GET /index" do
    it "returns http success" do
      get root_path
      expect(response).to have_http_status(:success)
    end

    it "renders the welcome message" do
      get root_path
      expect(response.body).to include("Hello World")
    end
  end
end
