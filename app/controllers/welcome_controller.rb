class WelcomeController < ApplicationController
  def index
  end

  def counter
    session[:counter] ||= 0
    session[:counter] += 1
    @count = session[:counter]

    render partial: "counter"
  end
end
