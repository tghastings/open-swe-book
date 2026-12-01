# Chapter 6, §6.2.1 (The Modularity Principle) — information hiding.
# The same UserStore surface with two different secrets; the caller never changes.
# Run: ruby userstore_hiding.rb
require "json"
require "tmpdir"

class FileUserStore                    # the secret: one JSON file of all users
  def initialize(path) = @path = path
  def find(id) = load[id]              # nil for an unknown id
  def save(record)
    File.write(@path, JSON.dump(load.merge(record["id"] => record)))
  end
  private def load                     # no file yet: no users yet
    File.exist?(@path) ? JSON.parse(File.read(@path)) : {}
  end
end

class MemoryUserStore                  # the new secret: an in-memory table.
  def initialize = @records = {}       # There is no interface to declare or
  def find(id) = @records[id]          # implement — any object that answers
  def save(record) = @records[record["id"]] = record   # find/save will do.
end

Dir.mktmpdir("userstore") do |dir|     # removed afterward
  [FileUserStore.new(File.join(dir, "users.json")), MemoryUserStore.new].each do |store|
    store.save({ "id" => "u7", "name" => "Kati" })  # the identical caller, untouched
    raise unless store.find("u7")["name"] == "Kati"
    raise unless store.find("nobody").nil?
  end
end

puts "both versions satisfy the same caller: OK"
